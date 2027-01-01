from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.forms import ModelForm
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.roles import has_role, require_role
from patients.models import Patient
from .models import Visit, visits_on


class BookingForm(ModelForm):
    class Meta:
        model = Visit
        fields = ['patient', 'doctor']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doctor'].queryset = get_user_model().objects.filter(
            is_active=True, groups__name='Doctor'
        ).order_by('username')


def visible_visits(user):
    visits = Visit.objects.select_related('patient', 'doctor')
    if has_role(user, 'Receptionist'):
        return visits
    if has_role(user, 'Doctor'):
        return visits.filter(doctor=user)
    return visits.none()


@login_required
def queue(request):
    if not (has_role(request.user, 'Receptionist') or has_role(request.user, 'Doctor')):
        for role, page in [('Nurse', 'beds'), ('Housekeeper', 'beds'), ('Pharmacist', 'inventory'), ('Manager', 'reports'), ('Patient', 'portal')]:
            if has_role(request.user, role):
                return redirect(page)
    visits = visible_visits(request.user).filter(visits_on(timezone.localdate()))
    totals = {status: 0 for status in Visit.Status}
    for visit in visits:
        totals[visit.status] += 1
    counts = [(status.label, totals[status]) for status in Visit.Status]
    return render(request, 'queue.html', {'title': "Today's queue", 'visits': visits, 'counts': counts})


@login_required
def history(request):
    if not (has_role(request.user, 'Receptionist') or has_role(request.user, 'Doctor')):
        raise PermissionDenied
    visits = visible_visits(request.user).filter(status=Visit.Status.COMPLETED).order_by('-booked_at')
    return render(request, 'queue.html', {'title': 'Completed visits', 'visits': visits, 'history': True})


@login_required
def book(request, patient_id=None):
    require_role(request.user, 'Receptionist')
    patient = get_object_or_404(Patient, pk=patient_id) if patient_id else None
    form = BookingForm(request.POST if request.method == 'POST' else None, initial={'patient': patient})
    if request.method == 'POST' and form.is_valid():
        visit = form.save()
        messages.success(request, f"Booked visit #{visit.pk}.")
        return redirect('queue')
    return render(request, 'form.html', {'title': 'Book a walk-in visit', 'button': 'Add to queue', 'form': form})


@login_required
@require_POST
def advance(request, pk):
    require_role(request.user, 'Doctor')
    visits = Visit.objects.filter(visits_on(timezone.localdate()), pk=pk)
    if not request.user.is_superuser:
        visits = visits.filter(doctor=request.user)
    visit = get_object_or_404(visits)
    transitions = {Visit.Status.WAITING: Visit.Status.IN_PROGRESS, Visit.Status.IN_PROGRESS: Visit.Status.COMPLETED}
    expected = request.POST.get('current_status')
    timestamps = {'started_at': timezone.now()} if expected == Visit.Status.WAITING else {}
    if expected in transitions and visits.filter(status=expected).update(status=transitions[expected], **timestamps):
        messages.success(request, f"Updated visit #{visit.pk}.")
    else:
        messages.info(request, 'The visit has changed. Check the current queue.')
    return redirect('queue')

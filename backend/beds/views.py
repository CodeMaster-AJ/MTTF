from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.roles import require_role
from patients.models import Patient
from .models import Bed


class BedForm(forms.ModelForm):
    class Meta:
        model = Bed
        fields = ['ward', 'number']


@login_required
def board(request):
    require_role(request.user, 'Nurse', 'Housekeeper')
    beds = Bed.objects.select_related('patient')
    patients = Patient.objects.none()
    if request.user.is_superuser or request.user.groups.filter(name='Nurse').exists():
        patients = Patient.objects.filter(bed__isnull=True).order_by('full_name')
    return render(request, 'beds.html', {'beds': beds, 'patients': patients})


@login_required
def create(request):
    require_role(request.user, 'Nurse')
    form = BedForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('beds')
    return render(request, 'form.html', {'title': 'Add a bed', 'button': 'Save bed', 'form': form})


@login_required
@require_POST
def change(request, pk, action):
    transitions = {
        'admit': ('Nurse', Bed.State.AVAILABLE, Bed.State.OCCUPIED),
        'prepare': ('Nurse', Bed.State.OCCUPIED, Bed.State.DISCHARGE),
        'discharge': ('Nurse', Bed.State.DISCHARGE, Bed.State.CLEANING),
        'clean': ('Housekeeper', Bed.State.CLEANING, Bed.State.AVAILABLE),
    }
    if action not in transitions:
        from django.http import Http404
        raise Http404
    role, current, following = transitions[action]
    require_role(request.user, role)
    changes = {'state': following}
    if action == 'admit':
        patient = forms.ModelChoiceField(queryset=Patient.objects.all())
        try:
            changes['patient'] = patient.clean(request.POST.get('patient'))
        except forms.ValidationError:
            messages.error(request, 'Choose a registered patient.')
            return redirect('beds')
    if action == 'discharge':
        changes['patient'] = None
    bed = get_object_or_404(Bed, pk=pk)
    try:
        with transaction.atomic():
            changed = Bed.objects.filter(pk=bed.pk, state=current).update(**changes)
    except IntegrityError:
        changed = False
    if not changed:
        messages.error(request, 'The bed or patient assignment changed. Check the board and try again.')
    return redirect('beds')

from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.roles import require_role
from patients.models import Patient
from .models import Slot, Visit


class SlotForm(forms.ModelForm):
    class Meta:
        model = Slot
        fields = ['doctor', 'starts_at']
        widgets = {'starts_at': forms.DateTimeInput(attrs={'type': 'datetime-local'})}
        labels = {'starts_at': 'Start time (UTC, on the hour or half hour)'}

    def clean_starts_at(self):
        start = self.cleaned_data['starts_at']
        if start <= timezone.now() or start.minute not in (0, 30) or start.second or start.microsecond:
            raise forms.ValidationError('Choose a future half-hour slot.')
        return start


@login_required
def schedule(request):
    require_role(request.user, 'Receptionist', 'Doctor')
    reception = request.user.is_superuser or request.user.groups.filter(name='Receptionist').exists()
    slots = Slot.objects.select_related('doctor', 'visit__patient').order_by('starts_at')
    patients = Patient.objects.none()
    if reception:
        patients = Patient.objects.order_by('full_name')
    else:
        slots = slots.filter(doctor=request.user)
    return render(request, 'schedule.html', {'slots': slots, 'patients': patients, 'now': timezone.now()})


@login_required
def publish(request):
    require_role(request.user, 'Doctor')
    form = SlotForm(request.POST if request.method == 'POST' else None)
    doctors = get_user_model().objects.filter(groups__name='Doctor', is_active=True)
    if not request.user.is_superuser:
        doctors = doctors.filter(pk=request.user.pk)
    form.fields['doctor'].queryset = doctors
    form.initial['doctor'] = request.user.pk
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
            return redirect('schedule')
        except IntegrityError:
            form.add_error(None, 'That slot already exists.')
    return render(request, 'form.html', {'title': 'Publish a 30-minute slot', 'button': 'Publish', 'form': form})


def book_slot(slot, patient):
    try:
        with transaction.atomic():
            Visit.objects.create(patient=patient, doctor=slot.doctor, slot=slot)
        return True
    except IntegrityError:
        return False


@login_required
@require_POST
def reserve(request, pk):
    require_role(request.user, 'Receptionist')
    slot = get_object_or_404(Slot, pk=pk, starts_at__gt=timezone.now(), doctor__is_active=True)
    try:
        patient = forms.ModelChoiceField(queryset=Patient.objects.all()).clean(request.POST.get('patient'))
        if not book_slot(slot, patient):
            messages.error(request, 'This slot has already been reserved.')
    except forms.ValidationError:
        messages.error(request, 'Choose a registered patient.')
    return redirect('schedule')


@login_required
@require_POST
def missed(request, pk):
    require_role(request.user, 'Receptionist')
    changed = Visit.objects.filter(slot_id=pk, slot__starts_at__lt=timezone.now(), status=Visit.Status.WAITING).update(status=Visit.Status.MISSED)
    if not changed:
        messages.error(request, 'Only a past, waiting appointment can be marked as missed.')
    return redirect('schedule')

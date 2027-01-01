from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.roles import require_role
from appointments.models import Slot, Visit
from appointments.schedule import book_slot
from appointments.reminders import upcoming_reminders
from .models import Patient


@login_required
def portal(request):
    require_role(request.user, 'Patient')
    patient = Patient.objects.filter(account=request.user).first()
    slots = Slot.objects.filter(starts_at__gt=timezone.now(), visit__isnull=True, doctor__is_active=True)
    visits = Visit.objects.filter(patient=patient).select_related('slot', 'doctor').order_by('-booked_at')
    reminders = upcoming_reminders().filter(patient=patient)
    # Show a newly due reminder even if the minute worker has not run yet.
    reminders.filter(reminded_at__isnull=True).update(reminded_at=timezone.now())
    return render(request, 'portal.html', {
        'reminders': reminders.select_related('slot', 'doctor'), 'now': timezone.now(),
        'patient': patient, 'slots': slots.select_related('doctor').order_by('starts_at'), 'visits': visits,
    })


@login_required
@require_POST
def respond(request, pk):
    require_role(request.user, 'Patient')
    visit = get_object_or_404(Visit.objects.select_related('slot'), pk=pk, patient__account=request.user)
    active = Visit.objects.filter(pk=pk, status=Visit.Status.WAITING, slot__starts_at__gt=timezone.now())
    action = request.POST.get('action')
    if action == 'confirm':
        changed = active.filter(confirmed_at__isnull=True).update(confirmed_at=timezone.now())
    elif action == 'cancel' and visit.slot_id:
        changed = active.update(status=Visit.Status.CANCELLED, cancelled_slot_time=visit.slot.starts_at, slot=None)
    else:
        changed = False
    if not changed:
        messages.info(request, 'This appointment has already changed. Check its current status.')
    return redirect('portal')


@login_required
@require_POST
def reserve_own(request, pk):
    require_role(request.user, 'Patient')
    patient = get_object_or_404(Patient, account=request.user)
    slot = get_object_or_404(Slot, pk=pk, starts_at__gt=timezone.now(), doctor__is_active=True)
    if book_slot(slot, patient):
        messages.success(request, 'Your appointment is booked.')
    else:
        messages.error(request, 'This slot has already been reserved.')
    return redirect('portal')

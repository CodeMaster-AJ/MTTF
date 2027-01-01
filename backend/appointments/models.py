from django.conf import settings
from django.db import models

from patients.models import Patient


class Slot(models.Model):
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    starts_at = models.DateTimeField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=['doctor', 'starts_at'], name='unique_doctor_slot')]


def visits_on(date):
    """Walk-ins use booking date. Reserved visits use the scheduled date."""
    return models.Q(slot__isnull=True, cancelled_slot_time__isnull=True, booked_at__date=date) | models.Q(slot__starts_at__date=date)


class Visit(models.Model):
    class Status(models.TextChoices):
        WAITING = 'waiting', 'Waiting'
        IN_PROGRESS = 'in_progress', 'In consultation'
        CANCELLED = 'cancelled', 'Cancelled'
        MISSED = 'missed', 'No-show'
        COMPLETED = 'completed', 'Completed'

    patient = models.ForeignKey(Patient, on_delete=models.PROTECT)
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    slot = models.OneToOneField(Slot, null=True, blank=True, on_delete=models.PROTECT)
    reminded_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_slot_time = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    booked_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=16, choices=Status, default=Status.WAITING)

    class Meta:
        ordering = ['pk']

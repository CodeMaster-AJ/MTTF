from django.db import models

from patients.models import Patient


class Bed(models.Model):
    class State(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        OCCUPIED = 'occupied', 'Occupied'
        DISCHARGE = 'discharge', 'Discharge pending'
        CLEANING = 'cleaning', 'Needs cleaning'

    ward = models.CharField(max_length=80)
    number = models.CharField(max_length=20)
    state = models.CharField(max_length=16, choices=State, default=State.AVAILABLE)
    patient = models.OneToOneField(Patient, null=True, blank=True, on_delete=models.PROTECT)

    class Meta:
        ordering = ['ward', 'number']
        constraints = [models.UniqueConstraint(fields=['ward', 'number'], name='unique_ward_bed')]

    def __str__(self):
        return f'{self.ward} / {self.number}'

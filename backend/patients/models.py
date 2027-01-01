from django.conf import settings
from django.db import models


class Patient(models.Model):
    account = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                   limit_choices_to={'groups__name': 'Patient'})
    full_name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.full_name} (P{self.pk})"

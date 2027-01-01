from datetime import timedelta

from django.utils import timezone

from .models import Visit


def upcoming_reminders():
    """Only future, waiting appointments enter the 24-hour reminder window."""
    now = timezone.now()
    return Visit.objects.filter(
        status=Visit.Status.WAITING,
        slot__starts_at__gt=now,
        slot__starts_at__lte=now + timedelta(hours=24),
        patient__account__is_active=True,
        confirmed_at__isnull=True,
    )


def deliver_reminders():
    return upcoming_reminders().filter(reminded_at__isnull=True).update(reminded_at=timezone.now())

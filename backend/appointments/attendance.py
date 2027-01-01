from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from accounts.roles import has_role, require_role
from .models import Visit


@login_required
def report(request):
    require_role(request.user, 'Receptionist', 'Doctor', 'Manager')
    now = timezone.now()
    start = now.date() - timedelta(days=29)
    visits = Visit.objects.filter(slot__starts_at__date__gte=start, slot__starts_at__lt=now)
    if not (has_role(request.user, 'Manager') or has_role(request.user, 'Receptionist')):
        visits = visits.filter(doctor=request.user)
    outcomes = visits.aggregate(
        attended=Count('pk', filter=Q(status__in=[Visit.Status.IN_PROGRESS, Visit.Status.COMPLETED])),
        missed=Count('pk', filter=Q(status=Visit.Status.MISSED)),
        unresolved=Count('pk', filter=Q(status=Visit.Status.WAITING)),
    )
    known = outcomes['missed'] + outcomes['attended']
    rate = round(100 * outcomes['missed'] / known, 1) if known else None
    return render(request, 'attendance.html', {
        'start': start, 'end': now.date(), 'rate': rate, **outcomes,
    })

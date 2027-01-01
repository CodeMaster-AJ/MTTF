import csv

from django.contrib.auth.decorators import login_required
from django.db.models import Avg, F
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from accounts.roles import require_role
from appointments.models import Visit, visits_on
from beds.models import Bed
from pharmacy.models import Batch


def daily_metrics():
    today = timezone.localdate()
    visits = Visit.objects.filter(visits_on(today))
    # Walk-in booking is arrival. Scheduled appointments lack an arrival timestamp.
    wait = visits.filter(slot__isnull=True, started_at__isnull=False).aggregate(
        mean=Avg(F('started_at') - F('booked_at'))
    )['mean']
    beds = Bed.objects.count()
    occupied = Bed.objects.filter(patient__isnull=False).count()
    return {
        'Report date (UTC)': today.isoformat(),
        'Outpatient visits today': visits.count(),
        'Completed today (visit date)': visits.filter(status=Visit.Status.COMPLETED).count(),
        'Missed appointments today': visits.filter(status=Visit.Status.MISSED).count(),
        'Average walk-in wait (minutes)': round(wait.total_seconds() / 60, 1) if wait is not None else None,
        'Beds occupied now': occupied,
        'Total beds now': beds,
        'Bed utilization now (%)': round(100 * occupied / beds, 1) if beds else None,
        'Batches at or below stock threshold': Batch.objects.filter(quantity__lte=F('low_stock_level')).count(),
        'Expired batches with stock': Batch.objects.filter(expiry__lt=today, quantity__gt=0).count(),
    }


@login_required
def dashboard(request):
    require_role(request.user, 'Manager')
    return render(request, 'reports.html', {'metrics': daily_metrics()})


@login_required
def download(request):
    require_role(request.user, 'Manager')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="shoas-{timezone.localdate()}.csv"'
    writer = csv.writer(response)
    writer.writerow(['Metric', 'Value'])
    writer.writerows(daily_metrics().items())
    return response


@api_view(['GET'])
def report_api(request):
    require_role(request.user, 'Manager')
    return Response(daily_metrics())

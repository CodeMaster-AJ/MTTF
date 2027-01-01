from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from accounts.roles import require_role
from .models import visits_on
from .views import BookingForm, visible_visits


@api_view(['GET', 'POST'])
def visits(request):
    require_role(request.user, 'Receptionist', 'Doctor')
    if request.method == 'POST':
        require_role(request.user, 'Receptionist')
        form = BookingForm(request.data)
        if not form.is_valid():
            return Response(form.errors, status=400)
        visit = form.save()
        return Response({'id': visit.pk, 'status': visit.status}, status=201)
    queue = visible_visits(request.user).filter(visits_on(timezone.localdate()))
    return Response(list(queue.values('id', 'patient_id', 'doctor_id', 'status', 'slot_id')))

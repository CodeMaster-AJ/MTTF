from rest_framework.decorators import api_view
from rest_framework.response import Response

from accounts.roles import require_role
from .models import Patient
from .views import PatientForm


@api_view(['GET', 'POST'])
def patients(request):
    require_role(request.user, 'Receptionist')
    if request.method == 'POST':
        form = PatientForm(request.data)
        if not form.is_valid():
            return Response(form.errors, status=400)
        patient = form.save()
        return Response({'id': patient.pk, 'full_name': patient.full_name}, status=201)
    records = Patient.objects.order_by('full_name').values('id', 'full_name')
    return Response(list(records))

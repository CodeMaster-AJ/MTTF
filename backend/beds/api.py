from rest_framework.decorators import api_view
from rest_framework.response import Response

from accounts.roles import has_role, require_role
from .models import Bed


@api_view(['GET'])
def beds(request):
    require_role(request.user, 'Nurse', 'Housekeeper')
    fields = ['id', 'ward', 'number', 'state']
    if has_role(request.user, 'Nurse'):
        fields.append('patient_id')
    return Response(list(Bed.objects.values(*fields)))

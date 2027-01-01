from rest_framework.decorators import api_view
from rest_framework.response import Response

from accounts.roles import require_role
from .models import Batch
from .views import BatchForm


@api_view(['GET', 'POST'])
def batches(request):
    require_role(request.user, 'Pharmacist')
    if request.method == 'POST':
        form = BatchForm(request.data)
        if not form.is_valid():
            return Response(form.errors, status=400)
        batch = form.save()
        return Response({'id': batch.pk}, status=201)
    return Response(list(Batch.objects.values('id', 'medicine', 'lot', 'expiry', 'quantity', 'low_stock_level')))

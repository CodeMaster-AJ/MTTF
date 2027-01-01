from datetime import timedelta

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.roles import require_role
from .models import Batch


class BatchForm(forms.ModelForm):
    class Meta:
        model = Batch
        fields = ['medicine', 'lot', 'expiry', 'quantity', 'low_stock_level']
        widgets = {'expiry': forms.DateInput(attrs={'type': 'date'})}


@login_required
def inventory(request):
    require_role(request.user, 'Pharmacist')
    today = timezone.localdate()
    return render(request, 'inventory.html', {
        'batches': Batch.objects.all(), 'today': today, 'soon': today + timedelta(days=30),
    })


@login_required
def create(request):
    require_role(request.user, 'Pharmacist')
    form = BatchForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('inventory')
    return render(request, 'form.html', {'title': 'Receive a new batch', 'button': 'Save batch', 'form': form})


@login_required
@require_POST
def adjust(request, pk):
    require_role(request.user, 'Pharmacist')
    try:
        units = forms.IntegerField(min_value=1, max_value=2147483647).clean(request.POST.get('units'))
    except forms.ValidationError:
        messages.error(request, 'Enter a positive whole number of units.')
        return redirect('inventory')
    batch = Batch.objects.filter(pk=pk)
    action = request.POST.get('action')
    if action == 'receive':
        changed = batch.filter(quantity__lte=2147483647-units).update(quantity=F('quantity') + units)
    elif action == 'issue':
        changed = batch.filter(quantity__gte=units, expiry__gte=timezone.localdate()).update(quantity=F('quantity') - units)
    else:
        changed = False
    if not changed:
        messages.error(request, 'Stock change declined. Check the quantity, expiry and action.')
    return redirect('inventory')

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.forms import ModelForm
from django.shortcuts import redirect, render

from accounts.roles import require_role
from .models import Patient


class PatientForm(ModelForm):
    class Meta:
        model = Patient
        fields = ['full_name']


@login_required
def directory(request):
    require_role(request.user, 'Receptionist')
    query = request.GET.get('q', '').strip()
    patients = Patient.objects.order_by('full_name', 'id')
    if query:
        patients = patients.filter(full_name__icontains=query)
    return render(request, 'directory.html', {'patients': patients, 'query': query})


@login_required
def register(request):
    require_role(request.user, 'Receptionist')
    form = PatientForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        patient = form.save()
        messages.success(request, f"Registered {patient}.")
        return redirect('book_patient', patient_id=patient.pk)
    return render(request, 'form.html', {'title': 'Register a patient', 'button': 'Register patient', 'form': form})

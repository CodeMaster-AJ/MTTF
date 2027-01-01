from django.contrib import admin

from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'account']
    search_fields = ['full_name', 'account__username']
    autocomplete_fields = ['account']

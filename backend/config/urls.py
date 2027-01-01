from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView

from appointments import api as appointment_api
from beds import api as bed_api
from patients import api as patient_api
from pharmacy import api as pharmacy_api
from analytics import views as analytics
from appointments import views as appointments
from django.urls import include, path
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(['GET'])
@permission_classes([AllowAny])
def health(request):
    return Response({'status': 'ok'})


urlpatterns = [
    path('', appointments.queue, name='queue'),
    path('login/', LoginView.as_view(template_name='login.html', redirect_authenticated_user=True), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('patients/', include('patients.urls')),
    path('appointments/', include('appointments.urls')),
    path('beds/', include('beds.urls')),
    path('pharmacy/', include('pharmacy.urls')),
    path('reports/', analytics.dashboard, name='reports'),
    path('reports/daily.csv', analytics.download, name='report_csv'),
    path('api/reports/daily/', analytics.report_api, name='report_api'),
    path('admin/', admin.site.urls),
    path('api/patients/', patient_api.patients),
    path('api/visits/', appointment_api.visits),
    path('api/beds/', bed_api.beds),
    path('api/batches/', pharmacy_api.batches),
    path('api/health/', health, name='health'),
    path('api/auth/', include('accounts.urls')),
]

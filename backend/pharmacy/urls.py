from django.urls import path
from . import views

urlpatterns = [
    path('', views.inventory, name='inventory'),
    path('receive/', views.create, name='new_batch'),
    path('<int:pk>/stock/', views.adjust, name='adjust_stock'),
]

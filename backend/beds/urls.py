from django.urls import path
from . import views

urlpatterns = [
    path('', views.board, name='beds'),
    path('new/', views.create, name='new_bed'),
    path('<int:pk>/<str:action>/', views.change, name='bed_action'),
]

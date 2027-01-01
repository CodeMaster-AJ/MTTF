from django.urls import path

from . import portal, views

urlpatterns = [
    path('me/', portal.portal, name='portal'),
    path('me/visit/<int:pk>/respond/', portal.respond, name='visit_response'),
    path('me/book/<int:pk>/', portal.reserve_own, name='reserve_own'),
    path('', views.directory, name='directory'),
    path('register/', views.register, name='register'),
]

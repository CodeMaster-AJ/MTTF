from django.urls import path

from . import attendance, schedule, views

urlpatterns = [
    path('attendance/', attendance.report, name='attendance'),
    path('schedule/', schedule.schedule, name='schedule'),
    path('schedule/new/', schedule.publish, name='publish'),
    path('schedule/<int:pk>/reserve/', schedule.reserve, name='reserve'),
    path('schedule/<int:pk>/missed/', schedule.missed, name='missed'),
    path('book/', views.book, name='book'),
    path('book/<int:patient_id>/', views.book, name='book_patient'),
    path('history/', views.history, name='history'),
    path('<int:pk>/advance/', views.advance, name='advance'),
]

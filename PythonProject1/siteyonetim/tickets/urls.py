from django.urls import path
from . import views

urlpatterns = [
    path('', views.register, name='register'),
    path('giris/', views.user_login, name='login'),
    path('cikis/', views.user_logout, name='logout'),
    path('list/', views.ticket_list, name='ticket_list'),
    path('new/', views.create_ticket, name='create_ticket'),
    path('detay/<int:pk>/', views.ticket_detail, name='ticket_detail'),
    path('analiz/', views.dashboard, name='dashboard'),
]
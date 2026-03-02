from django.urls import path
from . import views

app_name = 'overtime'

urlpatterns = [
    path('', views.overtime_list, name='list'),
    path('validate/<int:pk>/', views.overtime_validate, name='validate'),
    path('calculate/', views.overtime_calculate, name='calculate'),
]
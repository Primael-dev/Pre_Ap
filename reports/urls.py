from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.reports_index, name='index'),
    path('export/excel/', views.export_excel, name='excel'),
    path('export/csv/', views.export_csv, name='csv'),
]
from django.urls import path
from . import views
app_name = 'attendance'
urlpatterns = [
    path('qrcode/', views.qrcode_display, name='qrcode_display'),
    path('scan/', views.scan, name='scan'),
    path('process/', views.process_scan, name='process_scan'),
]
from django.contrib import admin
from .models import QRCode, Pointage

@admin.register(Pointage)
class PointageAdmin(admin.ModelAdmin):
    list_display = ['employee', 'type', 'date', 'timestamp', 'latitude', 'longitude']
    list_filter = ['type', 'date']
    search_fields = ['employee__first_name', 'employee__last_name']
    fields = ['employee', 'qrcode', 'type', 'date', 'timestamp', 'latitude', 'longitude']

@admin.register(QRCode)
class QRCodeAdmin(admin.ModelAdmin):
    list_display = ['date', 'token', 'created_at']
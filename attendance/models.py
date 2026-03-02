from django.db import models
from django.conf import settings
import uuid
from django.utils import timezone
# Create your models here.
class QRCode(models.Model):
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    date=models.DateField(unique=True)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"QRCode du {self.date}"
    
    def is_valid(self):
        return self.date==timezone.localdate()


class Pointage(models.Model):
    TYPE_CHOICES = [
        ('arrivee','Arrivée'),
        ('depart','Départ'),
    ]
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name='pointages')
    qrcode = models.ForeignKey(QRCode, on_delete=models.SET_NULL, null=True)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    timestamp = models.DateTimeField(default=timezone.now)
    date = models.DateField()
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    class Meta:
        unique_together = ('employee', 'type', 'date')
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.employee} - {self.type} - {self.date}"
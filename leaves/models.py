from django.db import models
from django.conf import settings

# Create your models here.

class Leave(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('approved', 'Approuvé'),
        ('rejected', 'Refusé'),
    ]
    TYPE_CHOICES = [
        ('conge', 'Congé'),
        ('maladie', 'Maladie'),
        ('absence', 'Absence'),
    ]

    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name='leaves')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    validated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='validated_leaves')
    created_at = models.DateTimeField(auto_now_add=True)
    justificatif = models.FileField(upload_to='justificatifs/', null=True, blank=True)

    def __str__(self):
        return f"{self.employee} - {self.type} ({self.start_date} → {self.end_date}) "
    
    
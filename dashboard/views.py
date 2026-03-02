from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from attendance.models import Pointage
from leaves.models import Leave
from accounts.models import User
from django.utils import timezone

@never_cache
@login_required
def index(request):
    today = timezone.localdate()

    pointages_today = Pointage.objects.filter(
        employee=request.user,
        date=today
    )

    arrivee = pointages_today.filter(type='arrivee').first()
    depart = pointages_today.filter(type='depart').first()

    mes_conges = Leave.objects.filter(employee=request.user).order_by('-created_at')[:3]

    stats = None
    demandes_en_attente = None
    pending_count = None

    if request.user.role in ['admin', 'manager']:
        total_employes = User.objects.filter(is_approved=True).count()
        presents = Pointage.objects.filter(type='arrivee', date=today).values('employee').distinct().count()
        absents = total_employes - presents
        demandes_en_attente = Leave.objects.filter(status='pending').count()
        stats = {
            'total': total_employes,
            'presents': presents,
            'absents': absents,
        }

    if request.user.role == 'admin':
        pending_count = User.objects.filter(is_approved=False).count()

    return render(request, 'dashboard/index.html', {
        'arrivee': arrivee,
        'depart': depart,
        'mes_conges': mes_conges,
        'stats': stats,
        'demandes_en_attente': demandes_en_attente,
        'pending_count': pending_count,
        'today': today,
    })
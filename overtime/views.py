from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from attendance.models import Pointage
from .models import Overtime
from datetime import time

@login_required
def overtime_list(request):
    if request.user.role in ['admin', 'manager']:
        overtimes = Overtime.objects.all().order_by('-date')
    else:
        overtimes = Overtime.objects.filter(employee=request.user).order_by('-date')
    return render(request, 'overtime/overtime_list.html', {'overtimes': overtimes})

@login_required
def overtime_validate(request, pk):
    if request.user.role not in ['admin', 'manager']:
        messages.error(request, "Accès refusé. Cette page est réservée aux administrateurs.")
        return redirect('dashboard:index')

    overtime = get_object_or_404(Overtime, pk=pk)
    overtime.validated = True
    overtime.validated_by = request.user
    overtime.save()
    messages.success(request, "Heures supplémentaires validées.")
    return redirect('overtime:list')

@login_required
def overtime_calculate(request):
    if request.user.role not in ['admin', 'manager']:
        messages.error(request, "Accès refusé. Cette page est réservée aux administrateurs.")
        return redirect('dashboard:index')

    heure_fin_normale = time(18, 30)
    today = timezone.localdate()
    mois = today.month
    annee = today.year
    calcules = 0

    from accounts.models import User
    employes = User.objects.filter(is_approved=True)

    for emp in employes:
        dates = Pointage.objects.filter(
            employee=emp,
            date__month=mois,
            date__year=annee
        ).values_list('date', flat=True).distinct()

        for date in dates:
            depart = Pointage.objects.filter(
                employee=emp, date=date, type='depart'
            ).first()

            if depart:
                heure_depart = depart.timestamp.astimezone().time()

                if heure_depart > heure_fin_normale:
                    minutes_sup = (
                        (heure_depart.hour * 60 + heure_depart.minute) -
                        (18 * 60 + 30)
                    )
                    heures_sup = round(minutes_sup / 60, 2)

                    if not Overtime.objects.filter(employee=emp, date=date).exists():
                        Overtime.objects.create(
                            employee=emp,
                            date=date,
                            hours=heures_sup
                        )
                        calcules += 1

    messages.success(request, f"{calcules} entrée(s) d'heures sup calculées.")
    return redirect('overtime:list')
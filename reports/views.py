from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils import timezone
from attendance.models import Pointage
from leaves.models import Leave
from accounts.models import User
import openpyxl
import csv
from django.contrib import messages

#create your views here

HEURE_DEBUT = (9, 0)
HEURE_FIN = (18, 30)
PAUSE_DEBUT = (13, 0)
PAUSE_FIN = (15, 0)
HEURES_NORMALES = 7.5

@login_required
def reports_index(request):
    if request.user.role not in ['admin', 'manager']:
        messages.error(request, "Accès refusé. Cette page est réservée aux administrateurs.")
        return redirect('dashboard:index')
    return render(request, 'reports/index.html')

def calcul_heures(pointages, emp):
    heures_total = 0
    dates = pointages.values_list('date', flat=True).distinct()
    for date in dates:
        arrivee = pointages.filter(date=date, type='arrivee').first()
        depart = pointages.filter(date=date, type='depart').first()
        if arrivee and depart:
            diff = depart.timestamp - arrivee.timestamp
            heures_brutes = diff.total_seconds() / 3600
            # Déduire la pause déjeuner (2h)
            heures_reelles = heures_brutes - 2
            heures_total += max(0, heures_reelles)
    return round(heures_total, 2)

def calcul_heures_sup(pointages):
    heures_sup = 0
    dates = pointages.values_list('date', flat=True).distinct()
    for date in dates:
        depart = pointages.filter(date=date, type='depart').first()
        if depart:
            heure_depart = depart.timestamp.astimezone().time()
            minutes_depart = heure_depart.hour * 60 + heure_depart.minute
            minutes_fin_normale = 18 * 60 + 30
            if minutes_depart > minutes_fin_normale:
                heures_sup += (minutes_depart - minutes_fin_normale) / 60
    return round(heures_sup, 2)

@login_required
def export_excel(request):
    if request.user.role not in ['admin', 'manager']:
        return redirect('dashboard:index')

    mois = int(request.GET.get('mois', timezone.now().month))
    annee = int(request.GET.get('annee', timezone.now().year))

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Presences {mois}-{annee}"

    headers = ['Employé', 'Département', 'Jours travaillés', 'Heures travaillées', 'Heures sup', 'Absences', 'Congés approuvés']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = openpyxl.styles.Font(bold=True, color="FFFFFF")
        cell.fill = openpyxl.styles.PatternFill(fill_type="solid", fgColor="3b9ede")

    employes = User.objects.filter(role='employee', is_approved=True)
    for row, emp in enumerate(employes, 2):
        pointages = Pointage.objects.filter(
            employee=emp,
            date__month=mois,
            date__year=annee
        )
        jours = pointages.filter(type='arrivee').count()
        heures = calcul_heures(pointages, emp)
        heures_sup = calcul_heures_sup(pointages)

        absences = Leave.objects.filter(
            employee=emp, type='absence',
            start_date__month=mois, start_date__year=annee
        ).count()

        conges = Leave.objects.filter(
            employee=emp, type='conge', status='approved',
            start_date__month=mois, start_date__year=annee
        ).count()

        ws.cell(row=row, column=1, value=emp.get_full_name())
        ws.cell(row=row, column=2, value=emp.department)
        ws.cell(row=row, column=3, value=jours)
        ws.cell(row=row, column=4, value=heures)
        ws.cell(row=row, column=5, value=heures_sup)
        ws.cell(row=row, column=6, value=absences)
        ws.cell(row=row, column=7, value=conges)

    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="presences_{mois}_{annee}.xlsx"'
    wb.save(response)
    return response

@login_required
def export_csv(request):
    if request.user.role not in ['admin', 'manager']:
        return redirect('dashboard:index')

    mois = int(request.GET.get('mois', timezone.now().month))
    annee = int(request.GET.get('annee', timezone.now().year))

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="presences_{mois}_{annee}.csv"'

    writer = csv.writer(response)
    writer.writerow(['Employé', 'Département', 'Jours travaillés', 'Heures travaillées', 'Heures sup', 'Absences', 'Congés approuvés'])

    employes = User.objects.filter(role='employee', is_approved=True)
    for emp in employes:
        pointages = Pointage.objects.filter(
            employee=emp,
            date__month=mois,
            date__year=annee
        )
        jours = pointages.filter(type='arrivee').count()
        heures = calcul_heures(pointages, emp)
        heures_sup = calcul_heures_sup(pointages)

        absences = Leave.objects.filter(
            employee=emp, type='absence',
            start_date__month=mois, start_date__year=annee
        ).count()

        conges = Leave.objects.filter(
            employee=emp, type='conge', status='approved',
            start_date__month=mois, start_date__year=annee
        ).count()

        writer.writerow([
            emp.get_full_name(), emp.department,
            jours, heures, heures_sup,
            absences, conges
        ])

    return response
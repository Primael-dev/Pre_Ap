from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.contrib import messages
from .models import QRCode, Pointage
import qrcode
import io
import base64
import math

def get_or_create_qrcode():
    today = timezone.localdate()
    qr, created = QRCode.objects.get_or_create(date=today)
    return qr

def generate_qr_image(token, request=None):
    if request:
        base_url = request.build_absolute_uri('/')[:-1]
    else:
        base_url = "http://192.168.1.9:8000"

    url = f"{base_url}/attendance/scan/?token={token}"
    qr = qrcode.make(url)
    buffer = io.BytesIO()
    qr.save(buffer, format='PNG')
    buffer.seek(0)
    img_b64 = base64.b64encode(buffer.getvalue()).decode()
    return img_b64

def qrcode_display(request):
    qr = get_or_create_qrcode()
    img = generate_qr_image(str(qr.token), request)
    return render(request, 'attendance/qrcode_display.html', {'qr_image': img, 'date': qr.date})

@login_required
def scan(request):
    token = request.GET.get('token')
    if not token:
        messages.error(request, "QR code invalide.")
        return redirect('dashboard:index')

    try:
        qr = QRCode.objects.get(token=token)
    except QRCode.DoesNotExist:
        messages.error(request, "QR code invalide.")
        return redirect('dashboard:index')

    if not qr.is_valid():
        messages.error(request, "Ce QR code a expiré.")
        return redirect('dashboard:index')

    return render(request, 'attendance/scan.html', {'token': token})

@login_required
def process_scan(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    token = request.POST.get('token')
    latitude = request.POST.get('latitude')
    longitude = request.POST.get('longitude')
    today = timezone.localdate()

    try:
        qr = QRCode.objects.get(token=token)
    except QRCode.DoesNotExist:
        return JsonResponse({'error': 'QR code invalide.'}, status=400)

    if not qr.is_valid():
        return JsonResponse({'error': 'QR code expiré.'}, status=400)

    # Localisation obligatoire
    if not latitude or not longitude:
        return JsonResponse({'error': 'La localisation est obligatoire pour pointer.'}, status=400)

    lat = float(latitude)
    lng = float(longitude)
    company_lat = 6.370701813598035
    company_lng = 2.450064815342069
    radius = 200

    distance = haversine(lat, lng, company_lat, company_lng)
    if distance > radius:
        return JsonResponse({'error': f"Vous êtes trop loin de l'entreprise ({int(distance)}m)."}, status=400)

    arrivee_existe = Pointage.objects.filter(employee=request.user, type='arrivee', date=today).exists()
    depart_existe = Pointage.objects.filter(employee=request.user, type='depart', date=today).exists()

    if arrivee_existe and depart_existe:
        return JsonResponse({'error': "Vous avez déjà pointé arrivée et départ aujourd'hui."}, status=400)

    type_pointage = 'depart' if arrivee_existe else 'arrivee'

    Pointage.objects.create(
        employee=request.user,
        qrcode=qr,
        type=type_pointage,
        date=today,
        latitude=lat,
        longitude=lng,
    )

    label = "Arrivée" if type_pointage == 'arrivee' else "Départ"
    return JsonResponse({'success': True, 'message': f"{label} enregistrée avec succès !", 'type': type_pointage})

def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
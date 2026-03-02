from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Leave
from django.contrib import messages

@login_required
def leave_list(request):
    leaves = Leave.objects.filter(employee=request.user).order_by('-created_at')
    return render(request, 'leaves/leave_list.html', {'leaves': leaves})

@login_required
def leave_create(request):
    if request.method == 'POST':
        type = request.POST.get('type')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        reason = request.POST.get('reason')
        justificatif = request.FILES.get('justificatif')

        Leave.objects.create(
            employee=request.user,
            type=type,
            start_date=start_date,
            end_date=end_date,
            reason=reason,
            justificatif=justificatif
        )
        messages.success(request, 'Demande envoyée avec succès.')
        return redirect('leaves:list')
    return render(request, 'leaves/leave_create.html')

@login_required
def leave_validate(request, pk):
    if request.user.role != 'admin':
        messages.error(request, "Accès refusé. Cette page est réservée aux administrateurs.")
        return redirect('dashboard:index')

    leave = get_object_or_404(Leave, pk=pk)
    action = request.POST.get('action')

    if action == 'approve':
        leave.status = 'approved'
        leave.validated_by = request.user
        leave.save()
        messages.success(request, "Congé approuvé.")
    elif action == 'reject':
        leave.status = 'rejected'
        leave.validated_by = request.user
        leave.save()
        messages.success(request, "Congé refusé.")

    return redirect('leaves:manage')

@login_required
def leave_manage(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès refusé. Cette page est réservée aux administrateurs.")
        return redirect('dashboard:index')
    leaves = Leave.objects.all().order_by('-created_at')
    return render(request, 'leaves/leave_manage.html', {'leaves': leaves})
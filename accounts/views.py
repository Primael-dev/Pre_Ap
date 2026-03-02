from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from .models import User
from .forms import RegisterForm

@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            user = User.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)
            if user is not None:
                if user.is_approved:
                    login(request, user)
                    next_url = request.POST.get('next') or request.GET.get('next') or 'dashboard:index'
                    return redirect(next_url)
                else:
                    messages.error(request, "Votre compte n'est pas encore approuvé par l'administrateur.")
            else:
                messages.error(request, "Email ou mot de passe incorrect.")
        except User.DoesNotExist:
            messages.error(request, "Email ou mot de passe incorrect.")
    return render(request, 'accounts/login.html', {'next': request.GET.get('next', '')})

@never_cache
def logout_view(request):
    logout(request)
    return redirect('accounts:login')

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_approved = False
            user.save()
            messages.success(request, "Compte créé. En attente d'approbation par l'administrateur.")
            return redirect('accounts:login')
        else:
            # Afficher les erreurs du formulaire
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field} : {error}")
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def users_pending(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès refusé.")
        return redirect('dashboard:index')
    pending_users = User.objects.filter(is_approved=False)
    return render(request, 'accounts/users_pending.html', {'pending_users': pending_users})

@login_required
def user_approve(request, pk):
    if request.user.role != 'admin':
        messages.error(request, "Accès refusé.")
        return redirect('dashboard:index')
    user = get_object_or_404(User, pk=pk)
    action = request.POST.get('action')
    if action == 'approve':
        user.is_approved = True
        user.save()
        messages.success(request, f"{user.get_full_name()} a été approuvé.")
    elif action == 'reject':
        user.delete()
        messages.success(request, "Compte supprimé.")
    return redirect('accounts:pending')

@login_required
def user_list(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès refusé.")
        return redirect('dashboard:index')
    users = User.objects.filter(is_approved=True).order_by('role', 'last_name')
    return render(request, 'accounts/user_list.html', {'users': users})

@login_required
def user_promote(request, pk):
    if request.user.role != 'admin':
        messages.error(request, "Accès refusé.")
        return redirect('dashboard:index')
    user = get_object_or_404(User, pk=pk)
    new_role = request.POST.get('role')
    if new_role in ['admin', 'manager', 'employee']:
        user.role = new_role
        user.save()
        messages.success(request, f"{user.get_full_name()} est maintenant {new_role}.")
    return redirect('accounts:user_list')

@login_required
def user_delete(request, pk):
    if request.user.role != 'admin':
        messages.error(request, "Accès refusé.")
        return redirect('dashboard:index')
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
        return redirect('accounts:user_list')
    nom = user.get_full_name()
    user.delete()
    messages.success(request, f"{nom} a été supprimé.")
    return redirect('accounts:user_list')
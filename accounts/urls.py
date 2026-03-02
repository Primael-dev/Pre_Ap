from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('pending/', views.users_pending, name='pending'),
    path('approve/<int:pk>/', views.user_approve, name='approve'),
    path('users/', views.user_list, name='user_list'),
    path('users/promote/<int:pk>/', views.user_promote, name='promote'),
    path('users/delete/<int:pk>/', views.user_delete, name='delete'),
]
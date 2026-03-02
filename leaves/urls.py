from django.urls import path
from . import views
app_name = 'leaves'
urlpatterns = [
    path('', views.leave_list, name='list'),
    path('create/', views.leave_create, name='create'),
    path('manage/', views.leave_manage, name='manage'),
    path('validate/<int:pk>/', views.leave_validate, name='validate'),
]


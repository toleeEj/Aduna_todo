from django.urls import path
from . import views

urlpatterns = [
    path('', views.task_list, name='task_list'),
    path('group-members/', views.group_members, name='group_members'),
    path('create/', views.task_create, name='task_create'),
    path('edit/<int:task_id>/', views.task_edit, name='task_edit'),
    path('toggle/<int:task_id>/', views.task_toggle, name='task_toggle'),
    path('delete/<int:task_id>/', views.task_delete, name='task_delete'),
]
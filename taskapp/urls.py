from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='task-dashboard'),
    path('create/', views.create_task, name='task-create'),
    path('edit/<int:pk>/', views.edit_task, name='task-edit'),
    path('delete/<int:pk>/', views.delete_task, name='task-delete'),
    path('toggle/<int:pk>/', views.toggle_complete, name='task-toggle'),
]

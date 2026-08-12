from django.urls import path
from . import views

urlpatterns = [
    path('projects/<int:project_pk>/kanban/', views.kanban_board, name='kanban_board'),
    path('projects/<int:project_pk>/tasks/create/', views.task_create, name='task_create'),
    path('<int:pk>/update-status/', views.update_task_status, name='update_task_status'),
    path('<int:pk>/', views.task_detail, name='task_detail'),
    path('<int:pk>/edit/', views.task_update, name='task_update'),
    path('<int:pk>/delete/', views.task_delete, name='task_delete'),
]

from django.urls import path
from . import views

urlpatterns = [
    path('tasks/<int:task_pk>/comments/add/', views.add_comment, name='add_comment'),
    path('<int:pk>/delete/', views.comment_delete, name='comment_delete'),
]

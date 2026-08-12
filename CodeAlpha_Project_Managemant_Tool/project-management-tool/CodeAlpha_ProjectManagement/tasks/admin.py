from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'status', 'priority', 'assigned_to', 'due_date', 'created_by']
    list_filter = ['status', 'priority', 'due_date', 'created_at']
    search_fields = ['title', 'description']
    raw_id_fields = ['assigned_to', 'created_by', 'project']

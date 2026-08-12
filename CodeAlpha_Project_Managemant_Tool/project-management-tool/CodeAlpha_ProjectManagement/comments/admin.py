from django.contrib import admin
from .models import Comment

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'task', 'created_at']
    list_filter = ['created_at']
    search_fields = ['content', 'user__username', 'task__title']
    raw_id_fields = ['user', 'task']

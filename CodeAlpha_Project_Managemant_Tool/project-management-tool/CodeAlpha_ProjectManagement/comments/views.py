from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .models import Comment
from tasks.models import Task
from notifications.models import Notification

def _broadcast_notification(user, message):
    if user and user.is_authenticated:
        notification = Notification.objects.create(user=user, message=message)
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f'user_{user.pk}_notifications',
            {
                'type': 'new_notification',
                'message': message,
                'notification_id': notification.pk,
            }
        )

@login_required
def add_comment(request, task_pk):
    task = get_object_or_404(Task, pk=task_pk)
    if not task.project.members.filter(user=request.user).exists():
        messages.error(request, 'You do not have access to this task.')
        return redirect('project_list')
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            comment = Comment.objects.create(task=task, user=request.user, content=content)
            messages.success(request, 'Comment added!')
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f'task_{task.pk}_comments',
                {
                    'type': 'comment_added',
                    'comment': {
                        'id': comment.id,
                        'user': comment.user.username,
                        'content': comment.content,
                        'created_at': comment.created_at.strftime('%b %d, %Y %H:%M'),
                    },
                }
            )
            if task.created_by != request.user:
                _broadcast_notification(task.created_by, f'{request.user.username} commented on your task: {task.title}')
            if task.assigned_to and task.assigned_to != request.user and task.assigned_to != task.created_by:
                _broadcast_notification(task.assigned_to, f'{request.user.username} commented on task assigned to you: {task.title}')
        else:
            messages.error(request, 'Comment cannot be empty.')
    return redirect('task_detail', pk=task_pk)

@login_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    task_pk = comment.task.pk
    if comment.user != request.user and not comment.task.project.members.filter(user=request.user, role='owner').exists():
        messages.error(request, 'You do not have permission to delete this comment.')
        return redirect('task_detail', pk=task_pk)
    if request.method == 'POST':
        comment.delete()
        messages.success(request, 'Comment deleted!')
    return redirect('task_detail', pk=task_pk)

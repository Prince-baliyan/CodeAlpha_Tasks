from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .models import Task
from .forms import TaskForm
from projects.models import Project
from notifications.models import Notification

def _create_notification(user, message):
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
def kanban_board(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    if not project.members.filter(user=request.user).exists():
        messages.error(request, 'You do not have access to this project.')
        return redirect('project_list')
    
    tasks = Task.objects.filter(project=project)
    todo_tasks = tasks.filter(status='todo')
    in_progress_tasks = tasks.filter(status='in_progress')
    done_tasks = tasks.filter(status='completed')
    
    context = {
        'project': project,
        'todo_tasks': todo_tasks,
        'in_progress_tasks': in_progress_tasks,
        'done_tasks': done_tasks,
    }
    return render(request, 'tasks/kanban.html', context)

@login_required
def task_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    if not project.members.filter(user=request.user).exists():
        messages.error(request, 'You do not have access to this project.')
        return redirect('project_list')
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.created_by = request.user
            task.save()
            messages.success(request, 'Task created successfully!')
            if task.assigned_to and task.assigned_to != request.user:
                _create_notification(task.assigned_to, f'You have been assigned to task: {task.title}')
            if project.created_by != request.user:
                _create_notification(project.created_by, f'New task created in project {project.name}: {task.title}')
            return redirect('kanban_board', project_pk=project.pk)
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'project': project})

@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not task.project.members.filter(user=request.user).exists():
        messages.error(request, 'You do not have access to this task.')
        return redirect('project_list')
    comments = task.comments.all()
    is_project_owner = task.project.members.filter(user=request.user, role='owner').exists()
    return render(request, 'tasks/task_detail.html', {'task': task, 'comments': comments, 'is_project_owner': is_project_owner})

@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not task.project.members.filter(user=request.user).exists():
        messages.error(request, 'You do not have access to this task.')
        return redirect('project_list')
    if request.method == 'POST':
        old_assigned_to = task.assigned_to
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully!')
            if task.assigned_to and task.assigned_to != old_assigned_to and task.assigned_to != request.user:
                _create_notification(task.assigned_to, f'You have been assigned to task: {task.title}')
            if task.assigned_to and task.assigned_to != request.user:
                _create_notification(task.assigned_to, f'Task assigned to you has been updated: {task.title}')
            return redirect('task_detail', pk=task.pk)
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'task': task})

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not task.project.members.filter(user=request.user, role='owner').exists():
        messages.error(request, 'Only project owners can delete tasks.')
        return redirect('task_detail', pk=task.pk)
    if request.method == 'POST':
        project_pk = task.project.pk
        task.delete()
        messages.success(request, 'Task deleted successfully!')
        return redirect('kanban_board', project_pk=project_pk)
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})

@login_required
@require_POST
def update_task_status(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not task.project.members.filter(user=request.user).exists():
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    new_status = request.POST.get('status')
    if new_status in dict(Task.STATUS_CHOICES):
        task.status = new_status
        task.save()
        return JsonResponse({'success': True})
    return JsonResponse({'error': 'Invalid status'}, status=400)

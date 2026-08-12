from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Project, ProjectMember
from .forms import ProjectForm

@login_required
def project_list(request):
    projects = Project.objects.filter(members__user=request.user).distinct()
    return render(request, 'projects/project_list.html', {'projects': projects})

@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.created_by = request.user
            project.save()
            ProjectMember.objects.create(project=project, user=request.user, role='owner')
            messages.success(request, 'Project created successfully!')
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/project_form.html', {'form': form})

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.members.filter(user=request.user).exists():
        messages.error(request, 'You do not have access to this project.')
        return redirect('project_list')
    return render(request, 'projects/project_detail.html', {'project': project})

@login_required
def project_update(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.members.filter(user=request.user, role='owner').exists():
        messages.error(request, 'Only owners can edit projects.')
        return redirect('project_detail', pk=project.pk)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'projects/project_form.html', {'form': form, 'project': project})

@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.members.filter(user=request.user, role='owner').exists():
        messages.error(request, 'Only owners can delete projects.')
        return redirect('project_detail', pk=project.pk)
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Project deleted successfully!')
        return redirect('project_list')
    return render(request, 'projects/project_confirm_delete.html', {'project': project})

@login_required
def add_member(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.members.filter(user=request.user, role='owner').exists():
        messages.error(request, 'Only owners can add members.')
        return redirect('project_detail', pk=project.pk)
    if request.method == 'POST':
        username = request.POST.get('username')
        try:
            user = User.objects.get(username=username)
            if ProjectMember.objects.filter(project=project, user=user).exists():
                messages.error(request, 'User is already a member.')
            else:
                ProjectMember.objects.create(project=project, user=user, role='member')
                messages.success(request, f'{username} added to project!')
        except User.DoesNotExist:
            messages.error(request, 'User not found.')
    return redirect('project_detail', pk=project.pk)

@login_required
def remove_member(request, pk, user_id):
    project = get_object_or_404(Project, pk=pk)
    if not project.members.filter(user=request.user, role='owner').exists():
        messages.error(request, 'Only owners can remove members.')
        return redirect('project_detail', pk=project.pk)
    membership = get_object_or_404(ProjectMember, project=project, user_id=user_id)
    if membership.role == 'owner':
        messages.error(request, 'Cannot remove the project owner.')
        return redirect('project_detail', pk=project.pk)
    if request.method == 'POST':
        membership.delete()
        messages.success(request, 'Member removed successfully!')
    return redirect('project_detail', pk=project.pk)

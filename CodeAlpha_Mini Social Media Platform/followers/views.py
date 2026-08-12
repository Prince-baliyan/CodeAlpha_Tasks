from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect

from django.contrib.auth.models import User

from .models import Follow


@login_required(login_url='accounts:login')
def toggle_follow_view(request, user_id):
    """Toggle a follow relationship for the current user."""
    target_user = get_object_or_404(User, pk=user_id)
    if target_user == request.user:
        messages.error(request, 'You cannot follow yourself.')
        return redirect('posts:home')

    follow = Follow.objects.filter(follower=request.user, following=target_user).first()
    if follow:
        follow.delete()
        messages.info(request, f'You unfollowed {target_user.username}.')
    else:
        Follow.objects.create(follower=request.user, following=target_user)
        messages.success(request, f'You followed {target_user.username}.')
    return redirect('posts:home')

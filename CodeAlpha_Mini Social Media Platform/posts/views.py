from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from accounts.views import _resize_uploaded_image

from .models import Comment, Like, Post
from followers.models import Follow


def _is_ajax(request):
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


def _create_post_from_request(request):
    """Create a post using the existing upload and validation flow."""

    content = request.POST.get("content", "").strip()
    image = request.FILES.get("image")

    resized_image = _resize_uploaded_image(image)

    if content or resized_image:
        Post.objects.create(
            user=request.user,
            content=content,
            image=resized_image or image
        )

        messages.success(
            request,
            "Post created successfully."
        )

    else:
        messages.error(
            request,
            "Post content cannot be empty."
        )


@login_required(login_url="accounts:login")
def home_view(request):
    """Show the authenticated user's feed."""

    if request.method == "POST":
        _create_post_from_request(request)
        return redirect("posts:home")

    posts = (
        Post.objects
        .select_related("user__profile")
        .prefetch_related(
            "comments__user__profile",
            "likes"
        )
        .all()
    )

    people = (
        User.objects
        .select_related("profile")
        .exclude(pk=request.user.pk)
        .order_by("username")
    )

    followed_user_ids = set(
        Follow.objects.filter(
            follower=request.user
        ).values_list(
            "following_id",
            flat=True
        )
    )

    return render(
        request,
        "posts/home.html",
        {
            "posts": posts,
            "people": people,
            "followed_user_ids": followed_user_ids,
        }
    )


@login_required(login_url="accounts:login")
def create_post_view(request):
    """Display the dedicated post composer."""

    if request.method == "POST":
        _create_post_from_request(request)
        return redirect("posts:home")

    return render(
        request,
        "posts/create_post.html"
    )


@login_required(login_url="accounts:login")
def add_comment_view(request, post_id):
    """Add a comment to an existing post."""

    post = get_object_or_404(
        Post,
        pk=post_id
    )

    if request.method != "POST":
        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Invalid request method."
                },
                status=405
            )

        return redirect("posts:home")

    content = request.POST.get(
        "content",
        ""
    ).strip()

    if not content:
        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Comment content cannot be empty."
                },
                status=400
            )

        messages.error(
            request,
            "Comment content cannot be empty."
        )

        return redirect("posts:home")

    comment = Comment.objects.create(
        post=post,
        user=request.user,
        content=content
    )

    if _is_ajax(request):
        comments = []

        for item in post.comments.select_related(
            "user"
        ).all():

            comments.append(
                {
                    "id": item.id,
                    "username": item.user.username,
                    "content": item.content,
                    "is_owner": item.user_id == request.user.id,
                    "delete_url": (
                        f"/posts/comments/"
                        f"{item.id}/delete/"
                    ),
                }
            )

        return JsonResponse(
            {
                "success": True,
                "message": "Comment added.",
                "post_id": post.id,
                "comment_id": comment.id,
                "comments": comments,
                "comment_count": post.comments.count(),
            }
        )

    messages.success(
        request,
        "Comment added."
    )

    return redirect("posts:home")


@login_required(login_url="accounts:login")
def toggle_like_view(request, post_id):
    """Toggle a like for the current user on a post."""

    post = get_object_or_404(
        Post,
        pk=post_id
    )

    if request.method != "POST":
        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Invalid request method."
                },
                status=405
            )

        return redirect("posts:home")

    like = Like.objects.filter(
        post=post,
        user=request.user
    ).first()

    if like:
        like.delete()
        liked = False
    else:
        Like.objects.create(
            post=post,
            user=request.user
        )
        liked = True

    like_count = post.likes.count()

    if _is_ajax(request):
        return JsonResponse(
            {
                "success": True,
                "liked": liked,
                "like_count": like_count,
                "post_id": post.id,
            }
        )

    return redirect("posts:home")


@login_required(login_url="accounts:login")
def delete_post_view(request, post_id):
    """Delete a post if the current user owns it."""

    post = get_object_or_404(
        Post,
        pk=post_id
    )

    if post.user != request.user:

        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "You cannot delete this post."
                },
                status=403
            )

        messages.error(
            request,
            "You cannot delete this post."
        )

        return redirect("posts:home")

    if request.method != "POST":

        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Invalid request method."
                },
                status=405
            )

        messages.error(
            request,
            "Invalid request method."
        )

        return redirect("posts:home")

    post.delete()

    if _is_ajax(request):
        return JsonResponse(
            {
                "success": True,
                "message": "Post deleted.",
                "post_id": post_id,
            }
        )

    messages.success(
        request,
        "Post deleted."
    )

    return redirect("posts:home")


@login_required(login_url="accounts:login")
def toggle_follow_view(request, user_id):
    """Follow or unfollow another user."""

    person = get_object_or_404(
        User,
        pk=user_id
    )

    if request.method != "POST":

        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Invalid request method."
                },
                status=405
            )

        return redirect("posts:home")

    if person == request.user:

        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "You cannot follow yourself."
                },
                status=400
            )

        messages.error(
            request,
            "You cannot follow yourself."
        )

        return redirect("posts:home")

    follow = Follow.objects.filter(
        follower=request.user,
        following=person
    ).first()

    if follow:
        follow.delete()
        following = False
        message = f"You unfollowed {person.username}."

    else:
        Follow.objects.create(
            follower=request.user,
            following=person
        )

        following = True
        message = f"You are now following {person.username}."

    if _is_ajax(request):
        return JsonResponse(
            {
                "success": True,
                "following": following,
                "user_id": person.id,
                "username": person.username,
                "message": message,
            }
        )

    messages.success(
        request,
        message
    )

    return redirect("posts:home")


@login_required(login_url="accounts:login")
def delete_comment_view(request, comment_id):
    """Delete a comment if the current user owns it."""

    comment = get_object_or_404(
        Comment.objects.select_related(
            "post",
            "user"
        ),
        pk=comment_id
    )

    post = comment.post

    if comment.user != request.user:

        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "You cannot delete this comment."
                },
                status=403
            )

        messages.error(
            request,
            "You cannot delete this comment."
        )

        return redirect("posts:home")

    if request.method != "POST":

        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Invalid request method."
                },
                status=405
            )

        messages.error(
            request,
            "Invalid request method."
        )

        return redirect("posts:home")

    comment.delete()

    if _is_ajax(request):

        comments = []

        for item in post.comments.select_related(
            "user"
        ).all():

            comments.append(
                {
                    "id": item.id,
                    "username": item.user.username,
                    "content": item.content,
                    "is_owner": item.user_id == request.user.id,
                    "delete_url": (
                        f"/posts/comments/"
                        f"{item.id}/delete/"
                    ),
                }
            )

        return JsonResponse(
            {
                "success": True,
                "message": "Comment deleted.",
                "post_id": post.id,
                "comment_count": post.comments.count(),
                "comments": comments,
            }
        )

    messages.success(
        request,
        "Comment deleted."
    )

    return redirect("posts:home")
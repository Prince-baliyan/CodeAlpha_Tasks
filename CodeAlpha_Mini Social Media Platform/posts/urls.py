from django.urls import path

from .views import (
    add_comment_view,
    create_post_view,
    home_view,
    toggle_like_view,
    delete_post_view,
    toggle_follow_view,
    delete_comment_view,
)


app_name = "posts"


urlpatterns = [
    # Home / Feed
    path(
        "",
        home_view,
        name="home",
    ),

    # Create Post
    path(
        "create-post/",
        create_post_view,
        name="create_post",
    ),

    # Add Comment
    path(
        "posts/<int:post_id>/comment/",
        add_comment_view,
        name="add_comment",
    ),

    # Delete Post
    path(
        "posts/<int:post_id>/delete/",
        delete_post_view,
        name="delete_post",
    ),

    # Like / Unlike Post
    path(
        "posts/<int:post_id>/like/",
        toggle_like_view,
        name="toggle_like",
    ),

    # Follow / Unfollow User
    path(
        "users/<int:user_id>/follow/",
        toggle_follow_view,
        name="toggle_follow",
    ),

    # Delete Comment
    path(
        "comments/<int:comment_id>/delete/",
        delete_comment_view,
        name="delete_comment",
    ),
]
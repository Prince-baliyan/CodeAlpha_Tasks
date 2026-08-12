from django.urls import path

from .views import toggle_follow_view

app_name = 'followers'

urlpatterns = [
    path('users/<int:user_id>/follow/', toggle_follow_view, name='toggle_follow'),
]

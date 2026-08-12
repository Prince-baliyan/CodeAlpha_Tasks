from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('projects/', include('projects.urls')),
    path('tasks/', include('tasks.urls')),
    path('comments/', include('comments.urls')),
    path('notifications/', include('notifications.urls')),
    path('', RedirectView.as_view(pattern_name='dashboard', permanent=False), name='home'),
]

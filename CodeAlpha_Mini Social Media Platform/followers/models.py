from django.contrib.auth.models import User
from django.db import models


class Follow(models.Model):
    """Tracks a follow relationship between two users."""
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following_relationships')
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers_relationships')

    class Meta:
        unique_together = ('follower', 'following')

    def __str__(self):
        return f'{self.follower.username} follows {self.following.username}'

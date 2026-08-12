from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from followers.models import Follow


class FollowTests(TestCase):
    def setUp(self):
        self.user_one = get_user_model().objects.create_user(username='dave', password='StrongPass123')
        self.user_two = get_user_model().objects.create_user(username='erin', password='StrongPass123')
        self.client.force_login(self.user_one)

    def test_follow_and_unfollow(self):
        self.client.post(reverse('followers:toggle_follow', args=[self.user_two.pk]))
        self.assertTrue(Follow.objects.filter(follower=self.user_one, following=self.user_two).exists())
        self.client.post(reverse('followers:toggle_follow', args=[self.user_two.pk]))
        self.assertFalse(Follow.objects.filter(follower=self.user_one, following=self.user_two).exists())

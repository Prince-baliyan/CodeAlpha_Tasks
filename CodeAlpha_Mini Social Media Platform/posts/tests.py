from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from posts.models import Comment, Like, Post


class PostTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='carol', password='StrongPass123')
        self.client.force_login(self.user)

    def test_create_post_comment_and_like(self):
        response = self.client.post(reverse('posts:home'), {'content': 'Hello from Django'})
        self.assertEqual(response.status_code, 302)
        post = Post.objects.get(content='Hello from Django')
        self.client.post(reverse('posts:add_comment', args=[post.pk]), {'content': 'Nice post'})
        self.assertEqual(post.comments.count(), 1)
        self.client.post(reverse('posts:toggle_like', args=[post.pk]))
        self.assertTrue(Like.objects.filter(post=post, user=self.user).exists())

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile


class AuthTests(TestCase):
    def test_register_creates_user_and_profile(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'alice',
                'email': 'alice@example.com',
                'password1': 'StrongPass123',
                'password2': 'StrongPass123',
            },
        )
        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(username='alice')
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_login_and_logout(self):
        user = get_user_model().objects.create_user(username='bob', password='StrongPass123')
        response = self.client.post(reverse('accounts:login'), {'username': 'bob', 'password': 'StrongPass123'})
        self.assertEqual(response.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)
        response = self.client.get(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 302)

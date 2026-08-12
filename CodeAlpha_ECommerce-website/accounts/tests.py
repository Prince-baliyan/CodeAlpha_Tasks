from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Address


class AuthenticationFlowTests(TestCase):
    def test_user_can_register_and_login(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'newuser',
                'first_name': 'New',
                'last_name': 'User',
                'email': 'newuser@example.com',
                'password1': 'StrongPassword123!',
                'password2': 'StrongPassword123!',
            },
            follow=False,
        )

        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(username='newuser')
        self.assertEqual(user.email, 'newuser@example.com')

        login_response = self.client.post(
            reverse('accounts:login'),
            {'username': 'newuser', 'password': 'StrongPassword123!'},
            follow=False,
        )
        self.assertEqual(login_response.status_code, 302)

    def test_password_reset_pages_are_available(self):
        response = self.client.get(reverse('accounts:password_reset'))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse('accounts:password_reset_done'))
        self.assertEqual(response.status_code, 200)

    def test_profile_page_requires_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)

    def test_profile_page_renders_dashboard_sections(self):
        user = get_user_model().objects.create_user(username='dashboarduser', email='dashboard@example.com', password='StrongPassword123!')
        Address.objects.create(
            user=user,
            label='Home',
            full_name='Dashboard User',
            phone='1234567890',
            address_line1='123 Test St',
            city='Testville',
            state='TS',
            country='USA',
            postal_code='12345',
        )

        self.client.force_login(user)
        response = self.client.get(reverse('accounts:profile'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')
        self.assertContains(response, 'Recent Orders')
        self.assertContains(response, 'Saved Addresses')
        self.assertContains(response, 'Recent Payments')

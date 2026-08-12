from django.contrib.messages.storage.fallback import FallbackStorage
from django.test import RequestFactory, TestCase
from django.contrib.auth import get_user_model
from django.core import mail

from orders.models import Order
from .models import Payment
from .views import initiate_online_payment, payment_status_view


class PaymentViewTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = get_user_model().objects.create_user(username='tester', email='tester@example.com', password='strong-pass-123')
        self.order = Order.objects.create(
            user=self.user,
            order_number='ORD-100001',
            shipping_name='Test User',
            shipping_phone='1234567890',
            shipping_email='tester@example.com',
            shipping_address='123 Main St',
            shipping_city='New York',
            shipping_state='NY',
            shipping_country='USA',
            shipping_postal_code='10001',
            payment_method='cod',
            subtotal='10.00',
            shipping_charge='0.00',
            tax_amount='0.80',
            discount_amount='0.00',
            grand_total='10.80',
        )
        self.payment = Payment.objects.create(
            order=self.order,
            user=self.user,
            payment_method='cod',
            amount=self.order.grand_total,
            status='pending',
        )

    def _build_request(self, path):
        request = self.factory.get(path)
        request.user = self.user
        setattr(request, 'session', {})
        messages = FallbackStorage(request)
        setattr(request, '_messages', messages)
        return request

    def test_payment_status_view_renders_payment_details(self):
        request = self._build_request('/payments/1/')

        response = payment_status_view(request, self.order.id)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Payment Status')
        self.assertContains(response, self.order.order_number)
        self.assertContains(response, 'Cash on Delivery')

    def test_initiate_online_payment_marks_order_as_pending(self):
        request = self._build_request('/payments/initiate/1/')

        response = initiate_online_payment(request, self.order.id)

        self.assertEqual(response.status_code, 302)
        payment = Payment.objects.get(order=self.order)
        self.assertEqual(payment.payment_method, 'online')
        self.assertEqual(payment.status, 'pending')

    def test_complete_payment_updates_order_and_sends_confirmation(self):
        self.client.force_login(self.user)

        response = self.client.post('/payments/1/complete/', follow=False)

        self.assertEqual(response.status_code, 302)
        payment = Payment.objects.get(order=self.order)
        self.assertEqual(payment.status, 'success')
        self.assertEqual(len(mail.outbox), 1)

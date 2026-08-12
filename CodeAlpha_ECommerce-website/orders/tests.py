from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from payments.models import PaymentMethod

from .forms import CheckoutForm
from .models import Order, OrderItem
from .models import ShippingMethod


class CheckoutFormTests(TestCase):
    def test_checkout_form_only_includes_active_shipping_and_payment_methods(self):
        active_shipping = ShippingMethod.objects.create(name='Express Delivery', description='Fast', delivery_days=2, price=Decimal('12.00'), is_active=True)
        ShippingMethod.objects.create(name='Same Day Delivery', description='Very fast', delivery_days=1, price=Decimal('24.00'), is_active=False)
        active_payment = PaymentMethod.objects.create(name='UPI', description='Instant', icon='wallet', is_active=True, sort_order=1)
        PaymentMethod.objects.create(name='Net Banking', description='Bank transfer', icon='bank', is_active=False, sort_order=2)

        form = CheckoutForm()

        self.assertIn((active_shipping.name, active_shipping.name), form.fields['shipping_method'].choices)
        self.assertNotIn(('Same Day Delivery', 'Same Day Delivery'), form.fields['shipping_method'].choices)
        self.assertIn((active_payment.name, active_payment.name), form.fields['payment_method'].choices)
        self.assertNotIn(('Net Banking', 'Net Banking'), form.fields['payment_method'].choices)


class OrderTrackingAndInvoiceTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='tracker',
            email='tracker@example.com',
            password='strong-pass-123',
        )
        self.order = Order.objects.create(
            user=self.user,
            order_number='ORD-000101',
            shipping_name='Test Customer',
            shipping_phone='1234567890',
            shipping_email='tracker@example.com',
            shipping_address='123 Example Street',
            shipping_city='Seattle',
            shipping_state='WA',
            shipping_country='USA',
            shipping_postal_code='98101',
            payment_method='cod',
            subtotal='20.00',
            shipping_charge='4.00',
            tax_amount='1.60',
            discount_amount='0.00',
            grand_total='25.60',
            status='shipped',
            payment_status='success',
            tracking_number='TRACK-1001',
            courier_name='FedEx',
            estimated_delivery_date='2026-07-31',
        )

    def test_tracking_page_renders_tracking_details(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('orders:tracking', args=[self.order.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Order Tracking')
        self.assertContains(response, 'TRACK-1001')
        self.assertContains(response, 'FedEx')

    def test_invoice_page_renders_invoice_details(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('orders:invoice', args=[self.order.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invoice')
        self.assertContains(response, self.order.order_number)
        self.assertContains(response, 'Cartify')

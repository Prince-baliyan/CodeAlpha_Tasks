from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from cart.models import Cart
from products.models import Brand, Category, Product


class BuyNowFlowTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='buyer', email='buyer@example.com', password='secret123')
        self.category = Category.objects.create(name='Electronics', slug='electronics', description='Test category')
        self.brand = Brand.objects.create(name='Cartify', slug='cartify', description='Test brand')
        image = SimpleUploadedFile('test-product.jpg', BytesIO(b'fake-image-bytes').getvalue(), content_type='image/jpeg')
        self.product = Product.objects.create(
            category=self.category,
            brand=self.brand,
            name='Smart Lamp',
            slug='smart-lamp',
            short_description='Bright and elegant',
            description='A smart lamp for modern spaces',
            price='99.00',
            discount_price='79.00',
            stock=10,
            sku='LAMP-001',
            image=image,
            is_active=True,
        )

    def test_buy_now_redirects_to_checkout_without_adding_to_cart(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('cart:buy_now', args=[self.product.id]))

        self.assertRedirects(response, reverse('orders:checkout'))
        self.assertFalse(Cart.objects.filter(user=self.user).exists())
        self.assertEqual(self.client.session.get('checkout_mode'), 'buy_now')

    def test_add_to_cart_increments_existing_quantity_without_duplicates(self):
        self.client.force_login(self.user)

        self.client.get(reverse('cart:add_to_cart', args=[self.product.id]))
        self.client.get(reverse('cart:add_to_cart', args=[self.product.id]))

        cart = Cart.objects.get(user=self.user)
        self.assertEqual(cart.items.count(), 1)
        self.assertEqual(cart.items.get(product=self.product).quantity, 2)

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from cart.models import Cart, CartItem
from core.models import NewsletterSubscriber
from products.models import Brand, Category, Product, ProductImage
from reviews.forms import ReviewForm


class CoreViewTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='reviewer',
            email='reviewer@example.com',
            password='strong-pass-123',
        )
        self.category = Category.objects.create(name='Electronics', slug='electronics')
        self.brand = Brand.objects.create(name='Cartify', slug='cartify')
        self.product = Product.objects.create(
            category=self.category,
            brand=self.brand,
            name='Test Product',
            slug='test-product',
            price='19.99',
            stock=10,
            sku='SKU-1',
            image='products/test.jpg',
            is_active=True,
        )

    def test_authenticated_user_sees_review_form_on_product_page(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('product_detail', kwargs={'slug': self.product.slug}))

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.context['form'], ReviewForm)

    def test_search_returns_products_matching_category_or_brand(self):
        self.category.name = 'Audio'
        self.category.slug = 'audio'
        self.category.save(update_fields=['name', 'slug'])
        self.brand.name = 'Nova'
        self.brand.slug = 'nova'
        self.brand.save(update_fields=['name', 'slug'])

        response = self.client.get(reverse('search_results'), {'q': 'audio'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)

        response = self.client.get(reverse('search_results'), {'q': 'nova'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)

    def test_cart_page_uses_real_product_image_when_available(self):
        self.client.force_login(self.user)
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1)
        ProductImage.objects.create(product=self.product, image='product-images/extra.jpg')

        response = self.client.get(reverse('cart:cart'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)
        self.assertContains(response, 'product-images/extra.jpg')

    def test_authenticated_user_can_submit_review(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('submit_review', args=[self.product.id]),
            {'rating': 5, 'title': 'Excellent value', 'comment': 'Great quality and fast delivery.'},
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(self.product.reviews.filter(user=self.user).exists())
        review = self.product.reviews.get(user=self.user)
        self.assertEqual(review.rating, 5)
        self.assertTrue(review.is_approved)

    def test_anonymous_user_is_redirected_to_login_for_review_submission(self):
        response = self.client.post(
            reverse('submit_review', args=[self.product.id]),
            {'rating': 5, 'title': 'Excellent value', 'comment': 'Great quality and fast delivery.'},
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('submit_review', args=[self.product.id])}",
        )

    def test_newsletter_subscription_saves_email(self):
        response = self.client.post(reverse('newsletter_subscribe'), {'email': 'subscriber@example.com'})

        self.assertEqual(response.status_code, 302)
        self.assertTrue(NewsletterSubscriber.objects.filter(email='subscriber@example.com').exists())

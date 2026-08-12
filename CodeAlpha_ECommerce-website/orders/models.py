from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from products.models import Product


class ShippingMethod(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default='')
    delivery_days = models.PositiveIntegerField(default=3)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['price', 'delivery_days', 'name']
        verbose_name = _('shipping method')
        verbose_name_plural = _('shipping methods')

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('packed', 'Packed'),
        ('shipped', 'Shipped'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('returned', 'Returned'),
        ('refunded', 'Refunded'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField(max_length=20, unique=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    shipping_name = models.CharField(max_length=120)
    shipping_phone = models.CharField(max_length=20)
    shipping_email = models.EmailField()
    shipping_address = models.TextField()
    shipping_city = models.CharField(max_length=100)
    shipping_state = models.CharField(max_length=100)
    shipping_country = models.CharField(max_length=100)
    shipping_postal_code = models.CharField(max_length=20)
    billing_address = models.TextField(blank=True, default='')
    billing_city = models.CharField(max_length=100, blank=True, default='')
    billing_state = models.CharField(max_length=100, blank=True, default='')
    billing_country = models.CharField(max_length=100, blank=True, default='')
    billing_postal_code = models.CharField(max_length=20, blank=True, default='')
    shipping_method = models.CharField(max_length=50, default='standard')
    payment_method = models.CharField(max_length=50, default='cod')
    tracking_number = models.CharField(max_length=100, blank=True, default='')
    courier_name = models.CharField(max_length=100, blank=True, default='')
    estimated_delivery_date = models.DateField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    return_requested = models.BooleanField(default=False)
    refund_requested = models.BooleanField(default=False)
    cancel_requested = models.BooleanField(default=False)
    order_notes = models.TextField(blank=True, default='')
    coupon_code = models.CharField(max_length=50, blank=True, default='')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    shipping_charge = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('order')
        verbose_name_plural = _('orders')

    def __str__(self):
        return self.order_number

    @property
    def is_cancellable(self):
        return self.status in {'pending', 'confirmed'}

    @property
    def tracking_steps(self):
        return [
            ('Order Placed', 'pending'),
            ('Confirmed', 'confirmed'),
            ('Packed', 'packed'),
            ('Shipped', 'shipped'),
            ('Out For Delivery', 'out_for_delivery'),
            ('Delivered', 'delivered'),
        ]

    @property
    def tracking_progress(self):
        steps = self.tracking_steps
        status_index = {name: idx for idx, (name, value) in enumerate(steps)}
        current_index = status_index.get(self.status_display, None)
        if current_index is None:
            return {'current': 0, 'completed': 0, 'remaining': len(steps)}
        completed = current_index
        current = current_index
        remaining = len(steps) - current_index - 1
        return {'current': current, 'completed': completed, 'remaining': remaining}

    @property
    def current_status_display(self):
        status_map = {
            'pending': 'Order Placed',
            'confirmed': 'Confirmed',
            'packed': 'Packed',
            'shipped': 'Shipped',
            'out_for_delivery': 'Out For Delivery',
            'delivered': 'Delivered',
            'cancelled': 'Cancelled',
            'returned': 'Returned',
            'refunded': 'Refunded',
        }
        return status_map.get(self.status, self.get_status_display())

    @property
    def status_display_for_tracking(self):
        return self.current_status_display


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_items')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))

    class Meta:
        verbose_name = _('order item')
        verbose_name_plural = _('order items')

    def __str__(self):
        return f'{self.order.order_number} - {self.product.name}'

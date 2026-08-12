from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from products.models import Product


class Cart(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='carts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('cart')
        verbose_name_plural = _('carts')

    def __str__(self):
        return f'Cart for {self.user.username}'

    def get_subtotal(self):
        return sum((item.get_total() for item in self.items.all()), Decimal('0.00'))

    def get_shipping_charge(self):
        return Decimal('0.00')

    def get_tax_amount(self):
        return (self.get_subtotal() * Decimal('0.08')).quantize(Decimal('0.01'))

    def get_discount_amount(self):
        return Decimal('0.00')

    def get_grand_total(self):
        return self.get_subtotal() + self.get_shipping_charge() + self.get_tax_amount() - self.get_discount_amount()


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('cart', 'product')

    def get_total(self):
        return self.product.get_sale_price() * self.quantity

from django.db import models
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text=_('Category name.'))
    slug = models.SlugField(max_length=120, unique=True, help_text=_('URL-friendly category slug.'))
    image = models.ImageField(upload_to='categories/', blank=True, null=True, help_text=_('Category image.'))
    description = models.TextField(blank=True, default='', help_text=_('Category description.'))
    is_active = models.BooleanField(default=True, help_text=_('Display category publicly.'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = _('category')
        verbose_name_plural = _('categories')

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text=_('Brand name.'))
    slug = models.SlugField(max_length=120, unique=True, help_text=_('URL-friendly brand slug.'))
    logo = models.ImageField(upload_to='brands/', blank=True, null=True, help_text=_('Brand logo.'))
    description = models.TextField(blank=True, default='', help_text=_('Brand description.'))
    is_active = models.BooleanField(default=True, help_text=_('Display brand publicly.'))

    class Meta:
        ordering = ['name']
        verbose_name = _('brand')
        verbose_name_plural = _('brands')

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', help_text=_('Category for the product.'))
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='products', help_text=_('Brand for the product.'))
    name = models.CharField(max_length=255, help_text=_('Product name.'))
    slug = models.SlugField(max_length=255, unique=True, help_text=_('URL-friendly product slug.'))
    short_description = models.CharField(max_length=255, blank=True, default='', help_text=_('Short description.'))
    description = models.TextField(blank=True, default='', help_text=_('Detailed description.'))
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Regular price.'))
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, help_text=_('Discounted price.'))
    stock = models.PositiveIntegerField(default=0, help_text=_('Available stock.'))
    sku = models.CharField(max_length=50, unique=True, help_text=_('Stock keeping unit.'))
    image = models.ImageField(upload_to='products/', help_text=_('Primary product image.'))
    is_featured = models.BooleanField(default=False, help_text=_('Show in featured picks.'))
    is_trending = models.BooleanField(default=False, help_text=_('Show in trending products.'))
    is_best_seller = models.BooleanField(default=False, help_text=_('Show in best sellers.'))
    is_new_arrival = models.BooleanField(default=False, help_text=_('Show in new arrivals.'))
    is_active = models.BooleanField(default=True, help_text=_('Display on the storefront.'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('product')
        verbose_name_plural = _('products')

    def __str__(self):
        return self.name

    def get_sale_price(self):
        if self.discount_price is not None:
            return self.discount_price
        return self.price


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', help_text=_('Parent product.'))
    image = models.ImageField(upload_to='product-images/', help_text=_('Additional product image.'))

    class Meta:
        ordering = ['id']
        verbose_name = _('product image')
        verbose_name_plural = _('product images')

    def __str__(self):
        return f'{self.product.name} image'

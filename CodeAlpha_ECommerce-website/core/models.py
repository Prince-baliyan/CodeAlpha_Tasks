from django.db import models
from django.utils.translation import gettext_lazy as _


class Banner(models.Model):
    title = models.CharField(max_length=255, help_text=_('Banner title.'))
    subtitle = models.CharField(max_length=255, blank=True, default='', help_text=_('Banner subtitle.'))
    image = models.ImageField(upload_to='banners/', help_text=_('Banner image.'))
    button_text = models.CharField(max_length=50, blank=True, default='', help_text=_('Call-to-action text.'))
    button_link = models.CharField(max_length=255, blank=True, default='', help_text=_('Call-to-action URL.'))
    is_active = models.BooleanField(default=True, help_text=_('Display the banner.'))

    class Meta:
        ordering = ['id']
        verbose_name = _('banner')
        verbose_name_plural = _('banners')

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    customer_name = models.CharField(max_length=100, help_text=_('Customer name.'))
    designation = models.CharField(max_length=100, blank=True, default='', help_text=_('Customer role or designation.'))
    image = models.ImageField(upload_to='testimonials/', blank=True, null=True, help_text=_('Customer image.'))
    review = models.TextField(help_text=_('Customer testimonial.'))
    rating = models.PositiveIntegerField(default=5, help_text=_('Star rating out of five.'))
    is_active = models.BooleanField(default=True, help_text=_('Display the testimonial.'))

    class Meta:
        ordering = ['-id']
        verbose_name = _('testimonial')
        verbose_name_plural = _('testimonials')

    def __str__(self):
        return self.customer_name


class Coupon(models.Model):
    code = models.CharField(max_length=50, unique=True, help_text=_('Coupon code.'))
    discount = models.DecimalField(max_digits=6, decimal_places=2, help_text=_('Discount amount or percentage.'))
    minimum_order = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text=_('Minimum order value.'))
    expiry_date = models.DateField(help_text=_('Coupon expiry date.'))
    is_active = models.BooleanField(default=True, help_text=_('Coupon is valid.'))

    class Meta:
        ordering = ['code']
        verbose_name = _('coupon')
        verbose_name_plural = _('coupons')

    def __str__(self):
        return self.code


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True, help_text=_('Subscriber email address.'))
    is_active = models.BooleanField(default=True, help_text=_('Subscription status.'))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('newsletter subscriber')
        verbose_name_plural = _('newsletter subscribers')

    def __str__(self):
        return self.email

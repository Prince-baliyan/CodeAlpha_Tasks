from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='userprofile',
        help_text=_('The associated user account.'),
    )
    profile_picture = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
        help_text=_('Upload a profile image.'),
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        help_text=_('Phone number for contact and orders.'),
    )
    address = models.CharField(max_length=255, blank=True, default='', help_text=_('Primary address.'))
    city = models.CharField(max_length=100, blank=True, default='', help_text=_('City name.'))
    state = models.CharField(max_length=100, blank=True, default='', help_text=_('State or region.'))
    country = models.CharField(max_length=100, blank=True, default='', help_text=_('Country name.'))
    postal_code = models.CharField(max_length=20, blank=True, default='', help_text=_('ZIP or postal code.'))
    date_of_birth = models.DateField(blank=True, null=True, help_text=_('Date of birth.'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('user profile')
        verbose_name_plural = _('user profiles')

    def __str__(self):
        return f'{self.user.username} profile'


class Address(models.Model):
    ADDRESS_TYPE_CHOICES = [
        ('shipping', 'Shipping'),
        ('billing', 'Billing'),
        ('both', 'Shipping & Billing'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='addresses')
    label = models.CharField(max_length=50, default='Home', help_text=_('Example: Home, Office, Weekend'))
    full_name = models.CharField(max_length=120, help_text=_('Recipient name.'))
    phone = models.CharField(max_length=20, help_text=_('Phone number.'))
    email = models.EmailField(blank=True, default='', help_text=_('Optional email.'))
    address_line1 = models.CharField(max_length=255, help_text=_('Street address line 1.'))
    address_line2 = models.CharField(max_length=255, blank=True, default='', help_text=_('Apartment, suite, floor, etc.'))
    city = models.CharField(max_length=100, help_text=_('City.'))
    state = models.CharField(max_length=100, help_text=_('State or region.'))
    country = models.CharField(max_length=100, help_text=_('Country.'))
    postal_code = models.CharField(max_length=20, help_text=_('Postal code.'))
    address_type = models.CharField(max_length=20, choices=ADDRESS_TYPE_CHOICES, default='both')
    is_default = models.BooleanField(default=False, help_text=_('Use this as the default address.'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_default', '-created_at']
        verbose_name = _('address')
        verbose_name_plural = _('addresses')

    def __str__(self):
        return f'{self.label} - {self.city}'

    @property
    def display_text(self):
        return f'{self.full_name} · {self.address_line1}, {self.city}, {self.state} {self.postal_code}'

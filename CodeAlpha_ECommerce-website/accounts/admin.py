from django.contrib import admin

from .models import Address, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'country', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone', 'city', 'country')
    list_filter = ('country', 'city', 'created_at')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Account', {'fields': ('user',)}),
        ('Profile', {'fields': ('profile_picture', 'phone', 'date_of_birth')}),
        ('Address', {'fields': ('address', 'city', 'state', 'country', 'postal_code')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'label', 'city', 'country', 'address_type', 'is_default', 'created_at')
    search_fields = ('user__username', 'label', 'city', 'country', 'full_name')
    list_filter = ('address_type', 'is_default', 'country')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')

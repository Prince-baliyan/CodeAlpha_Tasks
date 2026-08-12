from django.contrib import admin

from .models import Payment, PaymentMethod


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'is_active', 'sort_order', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    ordering = ('sort_order', 'name')
    actions = ['make_active', 'make_inactive']

    def make_active(self, request, queryset):
        queryset.update(is_active=True)

    make_active.short_description = 'Activate selected payment methods'

    def make_inactive(self, request, queryset):
        queryset.update(is_active=False)

    make_inactive.short_description = 'Deactivate selected payment methods'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'user', 'payment_method', 'status', 'amount', 'created_at')
    list_filter = ('status', 'payment_method')
    search_fields = ('order__order_number', 'user__username', 'transaction_id')
    ordering = ('-created_at',)

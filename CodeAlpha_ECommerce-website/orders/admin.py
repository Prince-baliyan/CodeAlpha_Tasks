from django.contrib import admin

from .models import Order, OrderItem, ShippingMethod


@admin.register(ShippingMethod)
class ShippingMethodAdmin(admin.ModelAdmin):
    list_display = ('name', 'delivery_days', 'price', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    ordering = ('price', 'delivery_days', 'name')
    actions = ['make_active', 'make_inactive']

    def make_active(self, request, queryset):
        queryset.update(is_active=True)

    make_active.short_description = 'Activate selected shipping methods'

    def make_inactive(self, request, queryset):
        queryset.update(is_active=False)

    make_inactive.short_description = 'Deactivate selected shipping methods'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'status', 'payment_status', 'tracking_number', 'courier_name', 'estimated_delivery_date', 'grand_total', 'created_at')
    list_filter = ('status', 'payment_status', 'payment_method', 'return_requested', 'refund_requested', 'cancel_requested')
    search_fields = ('order_number', 'user__username', 'shipping_name', 'shipping_email', 'tracking_number', 'courier_name')
    ordering = ('-created_at',)
    fieldsets = (
        ('Order', {'fields': ('user', 'order_number', 'status', 'payment_status')}),
        ('Shipping', {'fields': ('shipping_name', 'shipping_phone', 'shipping_email', 'shipping_address', 'shipping_city', 'shipping_state', 'shipping_country', 'shipping_postal_code', 'shipping_method')}),
        ('Tracking', {'fields': ('tracking_number', 'courier_name', 'estimated_delivery_date', 'delivered_at', 'return_requested', 'refund_requested', 'cancel_requested')}),
        ('Billing', {'fields': ('billing_address', 'billing_city', 'billing_state', 'billing_country', 'billing_postal_code')}),
        ('Pricing', {'fields': ('coupon_code', 'subtotal', 'shipping_charge', 'tax_amount', 'discount_amount', 'grand_total', 'payment_method', 'order_notes')}),
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'unit_price', 'total_price')
    search_fields = ('order__order_number', 'product__name')
    ordering = ('-order__created_at',)

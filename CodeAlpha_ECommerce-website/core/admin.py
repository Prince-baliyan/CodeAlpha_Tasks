from django.contrib import admin

from .models import Banner, Coupon, Testimonial


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'subtitle', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title', 'subtitle')
    ordering = ('id',)


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'designation', 'rating', 'is_active')
    list_filter = ('is_active', 'rating')
    search_fields = ('customer_name', 'designation', 'review')
    ordering = ('-id',)


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount', 'minimum_order', 'expiry_date', 'is_active')
    list_filter = ('is_active', 'expiry_date')
    search_fields = ('code',)
    date_hierarchy = 'expiry_date'
    ordering = ('expiry_date',)

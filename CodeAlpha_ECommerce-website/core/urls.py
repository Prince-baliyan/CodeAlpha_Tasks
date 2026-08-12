from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('shop/', views.shop_view, name='shop'),
    path('shop/category/<slug:slug>/', views.category_view, name='category'),
    path('shop/brand/<slug:slug>/', views.brand_view, name='brand'),
    path('product/<slug:slug>/', views.product_detail_view, name='product_detail'),
    path('product/<int:product_id>/review/', views.submit_review, name='submit_review'),
    path('search/', views.search_results_view, name='search_results'),
    path('newsletter/subscribe/', views.newsletter_subscribe_view, name='newsletter_subscribe'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('privacy/', views.privacy_view, name='privacy'),
    path('terms/', views.terms_view, name='terms'),
    path('faq/', views.faq_view, name='faq'),
    path('shipping-policy/', views.shipping_policy_view, name='shipping_policy'),
    path('returns/', views.return_policy_view, name='returns'),
]

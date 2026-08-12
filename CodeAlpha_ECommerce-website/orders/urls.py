from django.urls import path

from . import views

urlpatterns = [
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.order_history_view, name='order_history'),
    path('orders/<int:order_id>/', views.order_detail_view, name='order_detail'),
    path('orders/<int:order_id>/tracking/', views.tracking_view, name='tracking'),
    path('orders/<int:order_id>/invoice/', views.invoice_view, name='invoice'),
    path('orders/<int:order_id>/invoice/download/', views.invoice_download_view, name='invoice_download'),
    path('orders/<int:order_id>/action/', views.order_action_view, name='order_action'),
]

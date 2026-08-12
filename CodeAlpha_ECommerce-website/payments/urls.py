from django.urls import path

from . import views

urlpatterns = [
    path('history/', views.payment_history_view, name='payment_history'),
    path('<int:order_id>/status/', views.payment_status_view, name='payment_status'),
    path('<int:order_id>/initiate/', views.initiate_online_payment, name='initiate_online_payment'),
    path('<int:order_id>/retry/', views.retry_payment_view, name='retry_payment'),
    path('<int:order_id>/complete/', views.complete_payment_view, name='complete_payment'),
    path('<int:order_id>/fail/', views.fail_payment_view, name='fail_payment'),
]

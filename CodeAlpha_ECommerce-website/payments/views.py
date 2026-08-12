import os

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from orders.models import Order
from .models import Payment
from .services import create_razorpay_order, send_payment_status_email, verify_razorpay_signature


@login_required
def payment_status_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment, created = Payment.objects.get_or_create(
        order=order,
        user=request.user,
        defaults={
            'payment_method': order.payment_method or 'cod',
            'amount': order.grand_total,
            'status': 'pending',
        },
    )

    if payment.payment_method == 'online' and payment.status != 'success':
        payment.status = 'pending'
        payment.save(update_fields=['status'])

    if payment.status == 'pending' and payment.payment_method == 'cod':
        payment.status = 'pending'
        payment.save(update_fields=['status'])

    context = {
        'payment': payment,
        'order': order,
        'status_badge': payment.get_status_display(),
        'payment_method_label': payment.get_payment_method_display(),
        'razorpay_key_id': os.getenv('RAZORPAY_KEY_ID', '').strip(),
    }
    return render(request, 'payments/status.html', context)


@login_required
def initiate_online_payment(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment, _ = Payment.objects.get_or_create(
        order=order,
        user=request.user,
        defaults={'payment_method': 'online', 'amount': order.grand_total, 'status': 'pending'},
    )
    payment.payment_method = 'online'
    payment.amount = order.grand_total
    payment.status = 'pending'
    payment.transaction_id = payment.transaction_id or f'ONLINE-{order.id:06d}'
    payment.paid_at = None
    payment.save(update_fields=['payment_method', 'amount', 'status', 'transaction_id', 'paid_at'])

    gateway_response = create_razorpay_order(order, payment)
    if gateway_response.get('success'):
        payment.razorpay_order_id = gateway_response['order_id']
        payment.transaction_id = gateway_response['order_id']
        payment.save(update_fields=['razorpay_order_id', 'transaction_id'])
        messages.success(request, 'Razorpay order created successfully. You can complete the payment now.')
    else:
        messages.warning(request, gateway_response.get('error', 'Unable to create the Razorpay order right now.'))
    return redirect('payments:payment_status', order_id=order.id)


@login_required
def complete_payment_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment, _ = Payment.objects.get_or_create(
        order=order,
        user=request.user,
        defaults={'payment_method': order.payment_method or 'cod', 'amount': order.grand_total, 'status': 'success'},
    )

    razorpay_order_id = request.POST.get('razorpay_order_id') or request.GET.get('razorpay_order_id') or payment.razorpay_order_id
    razorpay_payment_id = request.POST.get('razorpay_payment_id') or request.GET.get('razorpay_payment_id') or payment.razorpay_payment_id
    razorpay_signature = request.POST.get('razorpay_signature') or request.GET.get('razorpay_signature') or payment.razorpay_signature

    if razorpay_order_id or razorpay_payment_id or razorpay_signature:
        if razorpay_signature and not verify_razorpay_signature(razorpay_order_id, razorpay_payment_id, razorpay_signature):
            payment.status = 'failed'
            payment.paid_at = None
            payment.razorpay_order_id = razorpay_order_id or payment.razorpay_order_id
            payment.razorpay_payment_id = razorpay_payment_id or payment.razorpay_payment_id
            payment.razorpay_signature = razorpay_signature or payment.razorpay_signature
            payment.save(update_fields=['status', 'paid_at', 'razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature'])
            order.payment_status = 'failed'
            order.save(update_fields=['payment_status'])
            send_payment_status_email(order, 'failed', 'online')
            messages.error(request, 'The Razorpay signature could not be verified. Please try again.')
            return redirect('payments:payment_status', order_id=order.id)

    payment.status = 'success'
    payment.paid_at = timezone.now()
    payment.razorpay_order_id = razorpay_order_id or payment.razorpay_order_id
    payment.razorpay_payment_id = razorpay_payment_id or payment.razorpay_payment_id
    payment.razorpay_signature = razorpay_signature or payment.razorpay_signature
    payment.transaction_id = razorpay_payment_id or payment.transaction_id or f'ONLINE-{order.id:06d}'
    payment.save(update_fields=['status', 'paid_at', 'razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature', 'transaction_id'])
    order.payment_status = 'success'
    order.status = 'confirmed'
    order.save(update_fields=['payment_status', 'status'])
    send_payment_status_email(order, 'success', 'online')
    messages.success(request, 'Payment completed successfully.')
    return redirect('payments:payment_status', order_id=order.id)


@login_required
def fail_payment_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment, _ = Payment.objects.get_or_create(
        order=order,
        user=request.user,
        defaults={'payment_method': order.payment_method or 'cod', 'amount': order.grand_total, 'status': 'failed'},
    )
    payment.status = 'failed'
    payment.paid_at = None
    payment.save(update_fields=['status', 'paid_at'])
    order.payment_status = 'failed'
    order.save(update_fields=['payment_status'])
    send_payment_status_email(order, 'failed', 'online')
    messages.error(request, 'Payment could not be completed. Please try again or choose another method.')
    return redirect('payments:payment_status', order_id=order.id)


@login_required
def retry_payment_view(request, order_id):
    return initiate_online_payment(request, order_id)


@login_required
def payment_history_view(request):
    payments = Payment.objects.filter(user=request.user).select_related('order').order_by('-created_at')
    return render(request, 'payments/history.html', {'payments': payments})

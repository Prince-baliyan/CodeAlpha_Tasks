from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from cart.models import Cart
from core.models import Coupon
from payments.models import Payment, PaymentMethod
from payments.services import send_order_confirmation_email, send_shipping_update_email
from products.models import Product
from .forms import CheckoutForm
from .models import Order, OrderItem, ShippingMethod


def _get_checkout_items(request, cart):
    if request.session.get('checkout_mode') == 'buy_now':
        session_items = request.session.get('checkout_items') or []
        if session_items:
            checkout_items = []
            for entry in session_items:
                product = Product.objects.filter(id=entry.get('product_id')).first()
                if not product:
                    continue
                quantity = int(entry.get('quantity', 1) or 1)
                if quantity <= 0:
                    continue
                line_total = product.get_sale_price() * quantity
                checkout_items.append({'product': product, 'quantity': quantity, 'line_total': line_total})
            return checkout_items

    if cart and cart.items.exists():
        return [
            {'product': item.product, 'quantity': item.quantity, 'line_total': item.get_total()}
            for item in cart.items.select_related('product').all()
        ]
    return []


def _get_checkout_totals(subtotal, shipping_charge, discount_amount):
    tax_amount = (subtotal * Decimal('0.08')).quantize(Decimal('0.01'))
    grand_total = subtotal + shipping_charge + tax_amount - discount_amount
    return tax_amount, grand_total


@login_required
def checkout_view(request):
    cart = Cart.objects.filter(user=request.user).first()
    checkout_items = _get_checkout_items(request, cart)
    if not checkout_items:
        messages.warning(request, 'Your cart is empty.')
        return redirect('home')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            selected_shipping_name = form.cleaned_data.get('shipping_method', '').strip()
            selected_payment_name = form.cleaned_data.get('payment_method', '').strip()
            selected_shipping = ShippingMethod.objects.filter(name=selected_shipping_name, is_active=True).first()
            selected_payment = PaymentMethod.objects.filter(name=selected_payment_name, is_active=True).first()

            if not selected_shipping or not selected_payment:
                messages.error(request, 'Please choose an active shipping and payment method.')
                return render(request, 'orders/checkout.html', {
                    'form': form,
                    'checkout_items': checkout_items,
                    'subtotal': sum((entry['line_total'] for entry in checkout_items), Decimal('0.00')),
                    'shipping_charge': Decimal('0.00'),
                    'tax_amount': Decimal('0.00'),
                    'discount_amount': Decimal('0.00'),
                    'grand_total': Decimal('0.00'),
                })

            for entry in checkout_items:
                if entry['quantity'] > entry['product'].stock:
                    messages.error(request, f'Only {entry["product"].stock} items available.')
                    return render(request, 'orders/checkout.html', {
                        'form': form,
                        'checkout_items': checkout_items,
                        'subtotal': sum((entry['line_total'] for entry in checkout_items), Decimal('0.00')),
                        'shipping_charge': Decimal('0.00'),
                        'tax_amount': Decimal('0.00'),
                        'discount_amount': Decimal('0.00'),
                        'grand_total': Decimal('0.00'),
                    })

            order = form.save(commit=False)
            order.user = request.user
            order.subtotal = sum((entry['line_total'] for entry in checkout_items), Decimal('0.00'))
            shipping_charge = selected_shipping.price
            tax_amount = (order.subtotal * Decimal('0.08')).quantize(Decimal('0.01'))
            discount_amount = Decimal('0.00')
            order.shipping_method = selected_shipping.name
            order.payment_method = selected_payment.name
            order.shipping_charge = shipping_charge
            order.tax_amount = tax_amount
            order.discount_amount = Decimal('0.00')
            order.grand_total = order.subtotal + shipping_charge + tax_amount
            order.status = 'pending'
            order.payment_status = 'pending'
            order.save()
            order.order_number = f'ORD-{order.id:06d}'
            order.save(update_fields=['order_number'])

            coupon_code = form.cleaned_data.get('coupon_code', '').strip()
            if coupon_code:
                coupon = Coupon.objects.filter(code__iexact=coupon_code, is_active=True).first()
                if coupon and coupon.expiry_date >= timezone.now().date():
                    if order.subtotal >= coupon.minimum_order:
                        discount_amount = min(coupon.discount, order.subtotal)
                        order.discount_amount = discount_amount
                        order.grand_total = max(order.subtotal + shipping_charge + tax_amount - discount_amount, Decimal('0.00'))
                        order.coupon_code = coupon.code
                        order.save(update_fields=['discount_amount', 'grand_total', 'coupon_code'])
                        messages.success(request, f'Coupon {coupon.code} applied successfully.')
                    else:
                        messages.warning(request, 'Coupon does not meet the minimum order requirement.')
                else:
                    messages.warning(request, 'Coupon code is invalid or expired.')

            Payment.objects.get_or_create(
                order=order,
                user=request.user,
                defaults={
                    'payment_method': order.payment_method or 'cod',
                    'amount': order.grand_total,
                    'status': 'pending',
                },
            )

            for entry in checkout_items:
                entry_product = entry['product']
                entry_quantity = entry['quantity']
                if entry_quantity > entry_product.stock:
                    messages.error(request, f'Only {entry_product.stock} items available.')
                    return redirect('orders:checkout')
                OrderItem.objects.create(
                    order=order,
                    product=entry_product,
                    quantity=entry_quantity,
                    unit_price=entry_product.get_sale_price(),
                    total_price=entry_product.get_sale_price() * entry_quantity,
                )
                entry_product.stock = max(entry_product.stock - entry_quantity, 0)
                entry_product.save(update_fields=['stock'])

            if request.session.get('checkout_mode') == 'buy_now':
                request.session.pop('checkout_mode', None)
                request.session.pop('checkout_items', None)
                request.session.modified = True
            else:
                if cart is not None:
                    cart.items.all().delete()

            send_order_confirmation_email(order)
            messages.success(request, 'Order placed successfully!')
            return redirect('orders:order_detail', order_id=order.id)
    else:
        form = CheckoutForm()

    subtotal = sum((entry['line_total'] for entry in checkout_items), Decimal('0.00'))
    default_shipping = ShippingMethod.objects.filter(is_active=True).order_by('price', 'delivery_days', 'name').first()
    shipping_charge = default_shipping.price if default_shipping else Decimal('0.00')
    tax_amount, grand_total = _get_checkout_totals(subtotal, shipping_charge, Decimal('0.00'))
    discount_amount = Decimal('0.00')
    context = {
        'form': form,
        'checkout_items': checkout_items,
        'subtotal': subtotal,
        'shipping_charge': shipping_charge,
        'tax_amount': tax_amount,
        'discount_amount': discount_amount,
        'grand_total': grand_total,
    }
    return render(request, 'orders/checkout.html', context)


@login_required
def order_history_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/order_history.html', {'orders': orders})


@login_required
def order_detail_view(request, order_id):
    order = Order.objects.filter(user=request.user, id=order_id).prefetch_related('items__product').first()
    if not order:
        messages.error(request, 'Order not found.')
        return redirect('orders:order_history')
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
def tracking_view(request, order_id):
    order = Order.objects.filter(user=request.user, id=order_id).prefetch_related('items__product').first()
    if not order:
        messages.error(request, 'Order not found.')
        return redirect('orders:order_history')

    steps = [
        ('Order Placed', 'pending'),
        ('Confirmed', 'confirmed'),
        ('Packed', 'packed'),
        ('Shipped', 'shipped'),
        ('Out For Delivery', 'out_for_delivery'),
        ('Delivered', 'delivered'),
    ]

    current_index = 0
    for idx, (_, value) in enumerate(steps):
        if order.status == value:
            current_index = idx
            break
        current_index = idx + 1

    context = {
        'order': order,
        'steps': steps,
        'current_index': current_index,
        'tracking_number': order.tracking_number or 'Pending',
        'courier_name': order.courier_name or 'Pending',
        'estimated_delivery_date': order.estimated_delivery_date or 'Pending',
    }
    return render(request, 'orders/tracking.html', context)


@login_required
def invoice_view(request, order_id):
    order = Order.objects.filter(user=request.user, id=order_id).prefetch_related('items__product').first()
    if not order:
        messages.error(request, 'Order not found.')
        return redirect('orders:order_history')
    return render(request, 'orders/invoice.html', {'order': order})


@login_required
def invoice_download_view(request, order_id):
    order = Order.objects.filter(user=request.user, id=order_id).prefetch_related('items__product').first()
    if not order:
        messages.error(request, 'Order not found.')
        return redirect('orders:order_history')

    response = render(request, 'orders/invoice.html', {'order': order, 'download': True})
    response['Content-Type'] = 'application/pdf'
    response['Content-Disposition'] = f'attachment; filename="invoice-{order.order_number}.pdf"'
    return response


@login_required
def order_action_view(request, order_id):
    order = Order.objects.filter(user=request.user, id=order_id).first()
    if not order:
        messages.error(request, 'Order not found.')
        return redirect('orders:order_history')

    action = request.GET.get('action', '')
    if action == 'cancel' and order.is_cancellable:
        order.status = 'cancelled'
        order.cancel_requested = True
        order.save(update_fields=['status', 'cancel_requested'])
        send_shipping_update_email(order)
        messages.success(request, 'Your cancellation request has been submitted.')
    elif action == 'return' and order.status == 'delivered':
        order.status = 'returned'
        order.return_requested = True
        order.save(update_fields=['status', 'return_requested'])
        send_shipping_update_email(order)
        messages.success(request, 'Your return request has been submitted.')
    elif action == 'refund' and order.status in {'returned', 'delivered'}:
        order.refund_requested = True
        order.save(update_fields=['refund_requested'])
        send_shipping_update_email(order)
        messages.success(request, 'Your refund request has been submitted.')
    else:
        messages.warning(request, 'This action is not available for the current order state.')

    return redirect('orders:order_detail', order_id=order.id)

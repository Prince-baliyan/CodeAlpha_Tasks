from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from products.models import Product

from .models import Cart, CartItem


def _get_or_create_cart(request):
    cart = Cart.objects.filter(user=request.user).first() if request.user.is_authenticated else None
    if cart is None:
        if request.user.is_authenticated:
            cart = Cart.objects.create(user=request.user)
        else:
            cart = Cart.objects.create(user=request.user) if request.user.is_authenticated else None
    return cart


def cart_view(request):
    request.session.pop('checkout_mode', None)
    request.session.pop('checkout_items', None)
    request.session.modified = True

    cart = _get_or_create_cart(request) if request.user.is_authenticated else None
    subtotal = cart.get_subtotal() if cart else Decimal('0.00')
    shipping_charge = cart.get_shipping_charge() if cart else Decimal('0.00')
    tax_amount = cart.get_tax_amount() if cart else Decimal('0.00')
    discount_amount = cart.get_discount_amount() if cart else Decimal('0.00')
    grand_total = cart.get_grand_total() if cart else Decimal('0.00')
    context = {
        'cart': cart,
        'subtotal': subtotal,
        'shipping_charge': shipping_charge,
        'tax_amount': tax_amount,
        'discount_amount': discount_amount,
        'grand_total': grand_total,
    }
    return render(request, 'cart.html', context)


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if product.stock <= 0:
        messages.error(request, 'This product is currently out of stock.')
        return redirect('product_detail', slug=product.slug)

    cart = _get_or_create_cart(request)
    if cart is None:
        messages.warning(request, 'Please log in to add items to your cart.')
        return redirect('accounts:login')

    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if created:
        item.quantity = 1
        item.save()
    else:
        available_space = product.stock - item.quantity
        if available_space <= 0:
            messages.error(request, f'Only {product.stock} items available.')
            return redirect('cart:cart')
        item.quantity += 1
        item.save()

    messages.success(request, f'{product.name} added to your cart.')
    return redirect('cart:cart')


@login_required
def buy_now(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if product.stock <= 0:
        messages.error(request, 'This product is currently out of stock.')
        return redirect('product_detail', slug=product.slug)

    session_items = request.session.get('checkout_items') or []
    updated_items = []
    seen = False
    for entry in session_items:
        if entry.get('product_id') == product.id:
            seen = True
            updated_items.append({'product_id': product.id, 'quantity': 1})
        else:
            updated_items.append(entry)
    if not seen:
        updated_items.append({'product_id': product.id, 'quantity': 1})
    request.session['checkout_mode'] = 'buy_now'
    request.session['checkout_items'] = updated_items
    request.session.modified = True

    messages.success(request, f'{product.name} is ready for checkout.')
    return redirect('orders:checkout')


def update_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    quantity_value = request.POST.get('quantity', '1')
    try:
        quantity = int(quantity_value)
    except (TypeError, ValueError):
        quantity = 1

    request.session.pop('checkout_mode', None)
    request.session.pop('checkout_items', None)
    request.session.modified = True

    if quantity <= 0:
        item.delete()
        messages.success(request, 'Item removed from cart.')
    else:
        if quantity > item.product.stock:
            messages.error(request, f'Only {item.product.stock} items available.')
            quantity = item.product.stock
        if quantity <= 0:
            item.delete()
            messages.success(request, 'Item removed from cart.')
        else:
            item.quantity = quantity
            item.save()
    return redirect('cart:cart')


def remove_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    request.session.pop('checkout_mode', None)
    request.session.pop('checkout_items', None)
    request.session.modified = True
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart:cart')

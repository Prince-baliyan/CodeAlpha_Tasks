from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from products.models import Product

from .models import Wishlist, WishlistItem


def wishlist_view(request):
    wishlist = Wishlist.objects.filter(user=request.user).first() if request.user.is_authenticated else None
    context = {'wishlist': wishlist}
    return render(request, 'wishlist.html', context)


def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if not request.user.is_authenticated:
        messages.warning(request, 'Please log in to save items to your wishlist.')
        return redirect('accounts:login')
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    item, created = WishlistItem.objects.get_or_create(wishlist=wishlist, product=product)
    if created:
        messages.success(request, f'{product.name} added to your wishlist.')
    else:
        messages.info(request, f'{product.name} is already in your wishlist.')
    return redirect('wishlist:wishlist')


def remove_from_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist = Wishlist.objects.filter(user=request.user).first()
    if wishlist is not None:
        WishlistItem.objects.filter(wishlist=wishlist, product=product).delete()
        messages.success(request, 'Item removed from your wishlist.')
    return redirect('wishlist:wishlist')

from django.shortcuts import get_object_or_404, render

from .models import Product


def product_catalog_view(request):
    products = Product.objects.filter(is_active=True).select_related('category', 'brand').order_by('-created_at')
    return render(request, 'shop.html', {'products': products, 'categories': [], 'query': ''})


def product_detail_json(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'components/product_card.html', {'product': product})

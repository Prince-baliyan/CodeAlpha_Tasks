from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from products.models import Product

from .forms import ReviewForm
from .models import Review


@login_required
def submit_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review, created = Review.objects.update_or_create(
                product=product,
                user=request.user,
                defaults={
                    'rating': form.cleaned_data['rating'],
                    'title': form.cleaned_data['title'],
                    'comment': form.cleaned_data['comment'],
                    'is_approved': True,
                },
            )
            messages.success(request, 'Your review has been saved.')
            return redirect('product_detail', slug=product.slug)
    else:
        form = ReviewForm()
    return render(request, 'product_detail.html', {'product': product, 'form': form, 'reviews': product.reviews.filter(is_approved=True)})

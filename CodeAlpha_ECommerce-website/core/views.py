from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import models
from django.shortcuts import get_object_or_404, redirect, render

from core.models import Banner, NewsletterSubscriber, Testimonial
from products.models import Brand, Category, Product
from reviews.forms import ReviewForm
from reviews.models import Review


def _category_context():
    return list(Category.objects.filter(is_active=True).order_by('name'))


def _product_context(products):
    return list(products.select_related('category', 'brand').prefetch_related('images'))


def home(request):
    featured_products = _product_context(
        Product.objects.filter(is_active=True, is_featured=True).order_by('-created_at')[:4]
    )
    trending_products = _product_context(
        Product.objects.filter(is_active=True, is_trending=True).order_by('-created_at')[:4]
    )
    new_arrivals = _product_context(
        Product.objects.filter(is_active=True, is_new_arrival=True).order_by('-created_at')[:4]
    )
    deal_product = Product.objects.filter(is_active=True).order_by('-created_at').first()
    best_sellers = _product_context(
        Product.objects.filter(is_active=True, is_best_seller=True).order_by('-created_at')[:4]
    )
    categories = _category_context()
    brands = list(Brand.objects.filter(is_active=True).order_by('name')[:8])
    testimonials = list(Testimonial.objects.filter(is_active=True).order_by('-id')[:3])
    banners = list(Banner.objects.filter(is_active=True).order_by('id')[:3])
    context = {
        'banners': banners,
        'categories': categories,
        'featured_products': featured_products,
        'trending_products': trending_products,
        'new_arrivals': new_arrivals,
        'best_sellers': best_sellers,
        'deal_product': deal_product,
        'brands': brands,
        'testimonials': testimonials,
    }
    return render(request, 'home.html', context)


def shop_view(request):
    products = Product.objects.filter(is_active=True).select_related('category', 'brand').prefetch_related('images').order_by('-created_at')
    query = (request.GET.get('q') or '').strip()
    if query:
        products = products.filter(name__icontains=query)
    context = {
        'products': _product_context(products),
        'categories': _category_context(),
        'query': query,
    }
    return render(request, 'shop.html', context)


def category_view(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = _product_context(Product.objects.filter(category=category, is_active=True).order_by('-created_at'))
    context = {'category': category, 'products': products, 'categories': _category_context()}
    return render(request, 'category.html', context)


def brand_view(request, slug):
    brand = get_object_or_404(Brand, slug=slug, is_active=True)
    products = _product_context(Product.objects.filter(brand=brand, is_active=True).order_by('-created_at'))
    context = {'brand': brand, 'products': products}
    return render(request, 'brand.html', context)


def product_detail_view(request, slug):
    product = Product.objects.filter(slug=slug, is_active=True).select_related('category', 'brand').first()
    if not product:
        product = Product.objects.filter(is_active=True).first()

    if product is None:
        return render(request, '404.html', status=404)

    reviews = product.reviews.filter(is_approved=True).select_related('user').order_by('-created_at')
    review_count = reviews.count()
    average_rating = round(sum((review.rating for review in reviews), 0) / review_count, 1) if review_count else 4.8

    related_products = Product.objects.filter(is_active=True).exclude(id=product.id).order_by('?')[:3]
    recently_viewed = []
    viewed_slugs = request.session.get('recently_viewed', [])
    if viewed_slugs:
        recently_viewed = list(Product.objects.filter(slug__in=viewed_slugs, is_active=True)[:4])

    viewed_list = [product.slug] + [slug_item for slug_item in viewed_slugs if slug_item != product.slug]
    request.session['recently_viewed'] = viewed_list[:6]

    context = {
        'product': product,
        'related_products': related_products,
        'reviews': reviews,
        'review_count': review_count,
        'average_rating': average_rating,
        'recently_viewed': recently_viewed,
        'form': ReviewForm(),
    }
    return render(request, 'product_detail.html', context)


@login_required(login_url='accounts:login')
def submit_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            if Review.objects.filter(product=product, user=request.user).exists():
                messages.info(request, 'You have already reviewed this product.')
                return redirect('product_detail', slug=product.slug)
            Review.objects.create(
                product=product,
                user=request.user,
                rating=form.cleaned_data['rating'],
                title=form.cleaned_data['title'],
                comment=form.cleaned_data['comment'],
                is_approved=True,
            )
            messages.success(request, 'Your review has been saved.')
            return redirect('product_detail', slug=product.slug)
        messages.error(request, 'Please fix the highlighted review fields and try again.')
    else:
        form = ReviewForm()

    reviews = product.reviews.filter(is_approved=True).select_related('user').order_by('-created_at')
    review_count = reviews.count()
    average_rating = round(sum((review.rating for review in reviews), 0) / review_count, 1) if review_count else 4.8
    return render(
        request,
        'product_detail.html',
        {
            'product': product,
            'form': form,
            'reviews': reviews,
            'review_count': review_count,
            'average_rating': average_rating,
            'related_products': Product.objects.filter(is_active=True).exclude(id=product.id).order_by('?')[:3],
            'recently_viewed': [],
        },
    )


def search_results_view(request):
    query = (request.GET.get('q') or '').strip()
    products = []
    suggestions = []
    if query:
        products = _product_context(
            Product.objects.filter(is_active=True)
            .select_related('category', 'brand')
            .prefetch_related('images')
            .filter(
                models.Q(name__icontains=query)
                | models.Q(category__name__icontains=query)
                | models.Q(brand__name__icontains=query)
                | models.Q(short_description__icontains=query)
                | models.Q(description__icontains=query)
            )[:12]
        )
    if not products:
        suggestions = list(
            Product.objects.filter(is_active=True).values_list('name', flat=True)[:6]
        ) + list(Category.objects.filter(is_active=True).values_list('name', flat=True)[:4]) + list(Brand.objects.filter(is_active=True).values_list('name', flat=True)[:4])
        suggestions = [item for item in suggestions if item][:8]
    context = {'query': query, 'products': products, 'suggestions': suggestions}
    return render(request, 'search_results.html', context)


def newsletter_subscribe_view(request):
    if request.method == 'POST':
        email = (request.POST.get('email') or '').strip().lower()
        if not email:
            messages.warning(request, 'Please enter an email address.')
        elif '@' not in email or '.' not in email.split('@', 1)[1]:
            messages.warning(request, 'Please enter a valid email address.')
        else:
            subscriber, created = NewsletterSubscriber.objects.get_or_create(email=email)
            if created:
                messages.success(request, 'Thanks for subscribing to Cartify updates!')
            else:
                messages.info(request, 'This email is already subscribed.')
    return redirect('home')


def about_view(request):
    return render(request, 'about.html')


def contact_view(request):
    return render(request, 'contact.html')


def privacy_view(request):
    return render(request, 'privacy_policy.html')


def terms_view(request):
    return render(request, 'terms_conditions.html')


def faq_view(request):
    return render(request, 'faq.html')


def shipping_policy_view(request):
    return render(request, 'shipping_policy.html')


def return_policy_view(request):
    return render(request, 'return_policy.html')

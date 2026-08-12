from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.contrib.auth.views import LogoutView as DjangoLogoutView
from django.contrib.auth.views import PasswordChangeView as DjangoPasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView, UpdateView

from cart.models import Cart
from orders.models import Order
from payments.services import send_welcome_email
from wishlist.models import Wishlist
from .forms import (
    AddressForm,
    CustomPasswordChangeForm,
    LoginForm,
    ProfileForm,
    RegisterForm,
)
from .models import Address, UserProfile


def get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


class RegisterView(SuccessMessageMixin, FormView):
    template_name = 'accounts/register.html'
    form_class = RegisterForm
    success_url = reverse_lazy('accounts:login')
    success_message = 'Registration successful. Please log in to continue.'

    def form_valid(self, form):
        user = form.save()
        get_or_create_profile(user)
        send_welcome_email(user)
        return super().form_valid(form)


class LoginView(SuccessMessageMixin, DjangoLoginView):
    template_name = 'accounts/login.html'
    form_class = LoginForm
    success_url = reverse_lazy('accounts:profile')
    success_message = 'Login successful.'
    redirect_authenticated_user = True


class LogoutView(SuccessMessageMixin, DjangoLogoutView):
    next_page = reverse_lazy('home')
    success_message = 'Logout successful.'

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        messages.success(request, self.success_message)
        return response


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile = get_or_create_profile(self.request.user)
        orders = Order.objects.filter(user=self.request.user).order_by('-created_at')[:3]
        cart = Cart.objects.filter(user=self.request.user).prefetch_related('items').first()
        wishlist = Wishlist.objects.filter(user=self.request.user).prefetch_related('items').first()
        payments = self.request.user.payments.select_related('order').order_by('-created_at')[:3]
        context.update({
            'profile': profile,
            'orders': orders,
            'wishlist_count': wishlist.items.count() if wishlist else 0,
            'cart_items_count': sum(item.quantity for item in cart.items.all()) if cart else 0,
            'cart_subtotal': cart.get_subtotal() if cart else 0,
            'addresses': self.request.user.addresses.order_by('-is_default', '-created_at')[:3],
            'payments': payments,
        })
        return context


class EditProfileView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    template_name = 'accounts/edit_profile.html'
    form_class = ProfileForm
    success_url = reverse_lazy('accounts:profile')
    success_message = 'Profile updated successfully.'

    def get_object(self):
        return get_or_create_profile(self.request.user)


class PasswordChangeView(SuccessMessageMixin, DjangoPasswordChangeView):
    template_name = 'accounts/change_password.html'
    form_class = CustomPasswordChangeForm
    success_url = reverse_lazy('accounts:profile')
    success_message = 'Password updated successfully.'


@login_required
def address_book_view(request):
    addresses = Address.objects.filter(user=request.user).order_by('-is_default', '-created_at')
    profile = get_or_create_profile(request.user)
    return render(request, 'accounts/address_book.html', {'addresses': addresses, 'profile': profile})


@login_required
def add_address_view(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        form.user = request.user
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, 'Address added successfully.')
            return redirect('accounts:address_book')
    else:
        form = AddressForm()
    return render(request, 'accounts/address_form.html', {'form': form, 'title': 'Add address'})


@login_required
def edit_address_view(request, address_id):
    address = Address.objects.filter(user=request.user, id=address_id).first()
    if not address:
        messages.error(request, 'Address not found.')
        return redirect('accounts:address_book')

    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        form.user = request.user
        if form.is_valid():
            form.save()
            messages.success(request, 'Address updated successfully.')
            return redirect('accounts:address_book')
    else:
        form = AddressForm(instance=address)
    return render(request, 'accounts/address_form.html', {'form': form, 'title': 'Edit address'})


@login_required
def delete_address_view(request, address_id):
    address = Address.objects.filter(user=request.user, id=address_id).first()
    if address:
        address.delete()
        messages.success(request, 'Address removed successfully.')
    return redirect('accounts:address_book')

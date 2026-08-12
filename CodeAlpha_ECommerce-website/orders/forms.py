from django import forms

from .models import Order, ShippingMethod


class CheckoutForm(forms.ModelForm):
    same_as_shipping = forms.BooleanField(required=False, initial=True, label='Billing address same as shipping')
    shipping_method = forms.ChoiceField(required=True, widget=forms.Select(attrs={'class': 'form-select'}))
    payment_method = forms.ChoiceField(required=True, widget=forms.Select(attrs={'class': 'form-select'}))

    class Meta:
        model = Order
        fields = (
            'shipping_name',
            'shipping_phone',
            'shipping_email',
            'shipping_address',
            'shipping_city',
            'shipping_state',
            'shipping_country',
            'shipping_postal_code',
            'billing_address',
            'billing_city',
            'billing_state',
            'billing_country',
            'billing_postal_code',
            'shipping_method',
            'payment_method',
            'order_notes',
            'coupon_code',
        )
        widgets = {
            'shipping_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}),
            'shipping_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'}),
            'shipping_email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}),
            'shipping_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Street address'}),
            'shipping_city': forms.TextInput(attrs={'class': 'form-control'}),
            'shipping_state': forms.TextInput(attrs={'class': 'form-control'}),
            'shipping_country': forms.TextInput(attrs={'class': 'form-control'}),
            'shipping_postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'billing_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'billing_city': forms.TextInput(attrs={'class': 'form-control'}),
            'billing_state': forms.TextInput(attrs={'class': 'form-control'}),
            'billing_country': forms.TextInput(attrs={'class': 'form-control'}),
            'billing_postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'order_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'coupon_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Coupon code'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        shipping_methods = ShippingMethod.objects.filter(is_active=True).order_by('price', 'delivery_days', 'name')
        payment_methods = []
        from payments.models import PaymentMethod

        payment_methods = PaymentMethod.objects.filter(is_active=True).order_by('sort_order', 'name')

        self.fields['shipping_method'].choices = [(method.name, method.name) for method in shipping_methods]
        self.fields['payment_method'].choices = [(method.name, method.name) for method in payment_methods]

        if not self.fields['shipping_method'].choices:
            self.fields['shipping_method'].choices = [('', 'No active shipping methods available')]
        if not self.fields['payment_method'].choices:
            self.fields['payment_method'].choices = [('', 'No active payment methods available')]

    def clean_shipping_method(self):
        shipping_method_name = self.cleaned_data.get('shipping_method', '').strip()
        if not ShippingMethod.objects.filter(name=shipping_method_name, is_active=True).exists():
            raise forms.ValidationError('Please choose an active shipping method.')
        return shipping_method_name

    def clean_payment_method(self):
        payment_method_name = self.cleaned_data.get('payment_method', '').strip()
        from payments.models import PaymentMethod

        if not PaymentMethod.objects.filter(name=payment_method_name, is_active=True).exists():
            raise forms.ValidationError('Please choose an active payment method.')
        return payment_method_name

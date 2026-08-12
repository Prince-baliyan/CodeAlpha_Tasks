from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, PasswordResetForm, UserCreationForm
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _

from .models import Address, UserProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)

    class Meta:
        model = get_user_model()
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Choose a username', 'autocomplete': 'username'})
        self.fields['first_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'First name', 'autocomplete': 'given-name'})
        self.fields['last_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Last name', 'autocomplete': 'family-name'})
        self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Email address', 'autocomplete': 'email'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Create a password', 'autocomplete': 'new-password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm password', 'autocomplete': 'new-password'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise ValidationError(_('A user with that email already exists.'))
        return email


class LoginForm(AuthenticationForm):
    username = forms.CharField(label=_('Username or Email'), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Username or email', 'autocomplete': 'username'})
        self.fields['password'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password', 'autocomplete': 'current-password'})

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username') or self.data.get('username') or self.data.get('username_or_email')
        password = cleaned_data.get('password') or self.data.get('password')

        if not username:
            self.add_error('username', _('This field is required.'))
            return cleaned_data

        if not password:
            self.add_error('password', _('This field is required.'))
            return cleaned_data

        user = None
        if '@' in username:
            user = get_user_model().objects.filter(email__iexact=username).first()
        else:
            user = get_user_model().objects.filter(username__iexact=username).first()

        if user is None:
            raise ValidationError(_('No account found for the provided credentials.'))

        request = getattr(self, 'request', None)
        authenticated_user = authenticate(request=request, username=user.username, password=password)
        if authenticated_user is None:
            raise ValidationError(_('The provided password is incorrect.'))

        self.user_cache = authenticated_user
        return cleaned_data

    def get_user(self):
        return self.user_cache


class ProfileForm(forms.ModelForm):
    phone = forms.CharField(
        required=False,
        validators=[RegexValidator(r'^\+?[1-9]\d{9,14}$', _('Enter a valid phone number.'))],
    )

    class Meta:
        model = UserProfile
        fields = (
            'profile_picture',
            'phone',
            'address',
            'city',
            'state',
            'country',
            'postal_code',
            'date_of_birth',
        )
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'profile_picture': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in self.fields:
            if field_name != 'profile_picture':
                self.fields[field_name].widget.attrs.update({'class': 'form-control'})

    def clean_profile_picture(self):
        image = self.cleaned_data.get('profile_picture')
        if image is None:
            return image
        if image.size > 2 * 1024 * 1024:
            raise ValidationError(_('Image size must be 2MB or less.'))
        if not image.content_type.startswith('image/'):
            raise ValidationError(_('Please upload a valid image file.'))
        return image


class ForgotPasswordForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Email address', 'autocomplete': 'email'})


class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Current password', 'autocomplete': 'current-password'})
        self.fields['new_password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'New password', 'autocomplete': 'new-password'})
        self.fields['new_password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm new password', 'autocomplete': 'new-password'})


class PasswordResetConfirmForm(forms.Form):
    new_password1 = forms.CharField(label=_('New password'), widget=forms.PasswordInput)
    new_password2 = forms.CharField(label=_('Confirm new password'), widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['new_password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'New password', 'autocomplete': 'new-password'})
        self.fields['new_password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm new password', 'autocomplete': 'new-password'})

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('new_password1')
        password2 = cleaned_data.get('new_password2')

        if password1 and password2 and password1 != password2:
            raise ValidationError(_('The two password fields didn\'t match.'))
        return cleaned_data

    def save(self):
        if self.user is None:
            return None
        self.user.set_password(self.cleaned_data['new_password1'])
        self.user.save()
        return self.user


class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = (
            'label',
            'full_name',
            'phone',
            'email',
            'address_line1',
            'address_line2',
            'city',
            'state',
            'country',
            'postal_code',
            'address_type',
            'is_default',
        )
        widgets = {
            'label': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Home, Office, etc.'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}),
            'address_line1': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Street address'}),
            'address_line2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apartment, suite, floor'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'address_type': forms.Select(attrs={'class': 'form-select'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['is_default'].label = _('Set as default address')

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('is_default'):
            Address.objects.filter(user=self.user, is_default=True).update(is_default=False)
        return cleaned_data

    @property
    def user(self):
        return getattr(self, '_user', None)

    @user.setter
    def user(self, value):
        self._user = value

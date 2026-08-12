from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'placeholder': 'Username', 'autocomplete': 'username'})
        self.fields['email'].widget.attrs.update({'placeholder': 'Email address', 'autocomplete': 'email'})
        self.fields['password1'].widget.attrs.update({'placeholder': 'Password', 'autocomplete': 'new-password'})
        self.fields['password2'].widget.attrs.update({'placeholder': 'Confirm password', 'autocomplete': 'new-password'})

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)


class ProfileForm(forms.Form):
    profile_picture = forms.ImageField(required=False)
    bio = forms.CharField(required=False, max_length=160, widget=forms.Textarea(attrs={'rows': 3}))
    location = forms.CharField(required=False, max_length=100)

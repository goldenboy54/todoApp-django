from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordResetForm
from .models import CustomUser

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    full_name = forms.CharField(required=True, max_length=150, label="Full Name")

    class Meta:
        model = CustomUser
        fields = ["username", "email", "password1", "password2"]
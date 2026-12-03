from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        label='ФИО',
        max_length=150,
        validators=[
            RegexValidator(r'^[А-Яа-яЁё -]+$', 'Только кириллица, пробелы и дефис')
        ]
    )

    username = forms.CharField(
        label='Логин',
        max_length=150,
        validators=[
            RegexValidator(r'^[a-zA-Z-]+$', 'Только латиница и дефис')
        ]
    )

    email = forms.EmailField(label='Email')
    consent = forms.BooleanField(
        label='Согласие на обработку персональных данных'
    )

    class Meta:
        model = User
        fields = ['first_name', 'username', 'email', 'password1', 'password2', 'consent']
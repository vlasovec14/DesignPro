import os
import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Application, Category


class RegisterForm(UserCreationForm):
    full_name = forms.CharField(
        label='ФИО',
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Иванов Иван Иванович'}),
    )
    username = forms.CharField(
        label='Логин',
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'latin_login'}),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'user@example.com'}),
    )
    agree = forms.BooleanField(
        label='Согласие на обработку персональных данных',
        required=True,
    )

    class Meta:
        model = User
        fields = ['full_name', 'username', 'email', 'password1', 'password2', 'agree']

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if not re.fullmatch(r'[A-Za-z0-9-]+', username):
            raise forms.ValidationError('Логин может содержать только латинские буквы, цифры и тире.')
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('Такой логин уже занят.')
        return username

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name', '').strip()
        if not full_name:
            raise forms.ValidationError('Введите ФИО.')

        if not re.fullmatch(r'[А-ЯЁа-яё\- ]+', full_name):
            raise forms.ValidationError('ФИО может содержать только кириллические буквы, дефис и пробелы.')

        parts = [p for p in full_name.split() if re.search(r'[А-ЯЁа-яё]', p)]
        if len(parts) < 2:
            raise forms.ValidationError('Введите фамилию и имя (и отчество, если требуется).')

        return full_name

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if not re.fullmatch(r'[A-Za-z-]+', username):
            raise forms.ValidationError('Логин может содержать только латинские буквы и дефис.')
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('Такой логин уже занят.')
        return username
    def save(self, commit=True):
        user = super().save(commit=False)
        full_name = self.cleaned_data['full_name'].strip()
        parts = full_name.split(maxsplit=1)
        user.last_name = parts[0]
        user.first_name = parts[1] if len(parts) > 1 else ''
        user.email = self.cleaned_data['email'].strip()
        if commit:
            user.save()
        return user


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['title', 'description', 'category', 'photo']
        labels = {
            'title': 'Название',
            'description': 'Описание',
            'category': 'Категория',
            'photo': 'Фото помещения или план (jpg, jpeg, png, bmp, до 2 МБ)',
        }

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if not photo:
            raise forms.ValidationError('Прикрепите фото или план помещения.')

        ext = os.path.splitext(photo.name)[1].lower()
        if ext not in ['.jpg', '.jpeg', '.png', '.bmp']:
            raise forms.ValidationError('Допустимые форматы: jpg, jpeg, png, bmp.')

        if photo.size > 2 * 1024 * 1024:
            raise forms.ValidationError('Максимальный размер файла — 2 МБ.')

        return photo


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        labels = {'name': 'Название категории'}

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if not name:
            raise forms.ValidationError('Введите название категории.')

        qs = Category.objects.filter(name__iexact=name)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise forms.ValidationError('Категория с таким названием уже существует.')

        return name


class StatusInProgressForm(forms.ModelForm):
    comment = forms.CharField(
        label='Комментарий',
        widget=forms.Textarea,
        required=True,
    )

    class Meta:
        model = Application
        fields = ['comment']


class StatusCompletedForm(forms.ModelForm):
    design_image = forms.ImageField(
        label='Изображение созданного дизайна',
        required=True,
    )

    class Meta:
        model = Application
        fields = ['design_image']
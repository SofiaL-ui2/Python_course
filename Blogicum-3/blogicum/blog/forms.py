"""Формы публикации, комментария и профиля."""

from django import forms
from django.contrib.auth import get_user_model

from .models import Comment, Post


class PostForm(forms.ModelForm):
    """Собрать данные публикации и принять необязательное изображение."""

    class Meta:
        """Выбрать поля записи и формат даты для браузера."""

        model = Post
        fields = ('title', 'text', 'pub_date', 'location', 'category', 'image')
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'},
            ),
        }


class CommentForm(forms.ModelForm):
    """Принять текст комментария без полей автора и публикации."""

    class Meta:
        """Оставить в форме только текст комментария."""

        model = Comment
        fields = ('text',)


class ProfileForm(forms.ModelForm):
    """Разрешить изменение имени, фамилии, логина и почты."""

    class Meta:
        """Ограничить набор доступных полей учётной записи."""

        model = get_user_model()
        fields = ('first_name', 'last_name', 'username', 'email')

"""Подключение блога к проекту Django."""

from django.apps import AppConfig


class BlogConfig(AppConfig):
    """Задать имя блога для панели администратора."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'blog'
    verbose_name = 'Блог'

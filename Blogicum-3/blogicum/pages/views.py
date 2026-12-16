"""Статические страницы и обработчики ошибок."""

from django.shortcuts import render
from django.views.generic import TemplateView


class AboutView(TemplateView):
    """Показать страницу о проекте."""

    template_name = 'pages/about.html'


class RulesView(TemplateView):
    """Показать правила сообщества."""

    template_name = 'pages/rules.html'


def csrf_failure(request, reason=''):
    """Вернуть страницу с кодом 403 при ошибке проверки CSRF."""
    return render(request, 'pages/403csrf.html', status=403)


def page_not_found(request, exception):
    """Показать страницу ошибки 404 для неизвестного адреса."""
    return render(request, 'pages/404.html', status=404)


def server_error(request):
    """Вернуть страницу ошибки 500 при сбое на сервере."""
    return render(request, 'pages/500.html', status=500)

"""Управление записями, категориями и местоположениями в админке."""

from django.contrib import admin

from .models import Category, Comment, Location, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Искать категории по названию и заполнять слаг автоматически."""

    list_display = ('title', 'slug', 'is_published')
    list_filter = ('is_published',)
    search_fields = ('title', 'slug')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    """Искать места по названию и отбирать их по статусу публикации."""

    list_display = ('name', 'is_published')
    list_filter = ('is_published',)
    search_fields = ('name',)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Фильтровать публикации и искать их по заголовку или тексту."""

    list_display = ('title', 'author', 'category', 'pub_date', 'is_published')
    list_filter = ('is_published', 'category')
    list_select_related = ('author', 'category')
    search_fields = ('title', 'text')


admin.site.register(Comment)

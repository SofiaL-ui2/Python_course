"""Страницы ленты, публикации и категории."""

from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import Category, Post

POSTS_ON_INDEX = 5


def published_posts(posts):
    """Отобрать записи, доступные читателям в момент запроса."""
    return posts.filter(
        is_published=True,
        pub_date__lte=timezone.now(),
        category__is_published=True,
    ).select_related('author', 'category', 'location')


def index(request):
    """Показать пять последних опубликованных записей."""
    post_list = published_posts(Post.objects.all())[:POSTS_ON_INDEX]
    return render(request, 'blog/index.html', {'post_list': post_list})


def post_detail(request, id):
    """Показать доступную запись по её первичному ключу."""
    post = get_object_or_404(published_posts(Post.objects.all()), pk=id)
    return render(request, 'blog/detail.html', {'post': post})


def category_posts(request, category_slug):
    """Показать опубликованную категорию и её доступные записи."""
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    post_list = published_posts(category.posts.all())
    return render(
        request,
        'blog/category.html',
        {'category': category, 'post_list': post_list},
    )

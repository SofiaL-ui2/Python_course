"""Лента, профили, публикации и комментарии."""

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post

POSTS_PER_PAGE = 10


def publication_conditions():
    """Условия доступа посетителей к опубликованным записям."""
    return Q(
        is_published=True,
        pub_date__lte=timezone.now(),
        category__is_published=True,
    )


def post_cards(posts):
    """Получить данные карточек вместе с количеством комментариев."""
    return posts.select_related('author', 'category', 'location').annotate(
        comment_count=Count('comments')
    ).order_by(*Post._meta.ordering)


def paginate(request, posts):
    """Вернуть запрошенную страницу списка публикаций."""
    return Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get('page'))


def index(request):
    """Показать страницу общей ленты доступных публикаций."""
    posts = post_cards(Post.objects.filter(publication_conditions()))
    return render(request, 'blog/index.html', {
        'page_obj': paginate(request, posts),
    })


def category_posts(request, category_slug):
    """Показать доступные записи опубликованной категории."""
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    posts = post_cards(category.posts.filter(publication_conditions()))
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': paginate(request, posts),
    })


def profile(request, username):
    """Показать профиль и открыть скрытые записи только их автору."""
    owner = get_object_or_404(get_user_model(), username=username)
    posts = owner.posts.all()
    if owner != request.user:
        posts = posts.filter(publication_conditions())
    return render(request, 'blog/profile.html', {
        'profile': owner,
        'page_obj': paginate(request, post_cards(posts)),
    })


@login_required
def edit_profile(request):
    """Сохранить изменения профиля текущего пользователя."""
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=request.user,
    )
    if form.is_valid():
        user = form.save()
        return redirect('blog:profile', username=user.username)
    return render(request, 'blog/user.html', {'form': form})


def visible_post_or_404(request, post_id):
    """Найти доступную запись или вернуть ошибку 404."""
    conditions = publication_conditions()
    if request.user.is_authenticated:
        conditions |= Q(author=request.user)
    posts = Post.objects.select_related('author', 'location', 'category')
    return get_object_or_404(posts.filter(conditions), pk=post_id)


def render_post(request, post, form):
    """Вывести запись, её комментарии и форму ответа."""
    return render(request, 'blog/detail.html', {
        'post': post,
        'form': form,
        'comments': post.comments.select_related('author'),
    })


def post_detail(request, post_id):
    """Открыть доступную публикацию с пустой формой комментария."""
    post = visible_post_or_404(request, post_id)
    return render_post(request, post, CommentForm())


@login_required
def create_post(request):
    """Записать публикацию от имени пользователя и открыть профиль."""
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES or None,
    )
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    """Сохранить изменения записи, только если запрос отправил автор."""
    post = get_object_or_404(Post, pk=post_id)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES or None,
        instance=post,
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    """Показать подтверждение и удалить запись по запросу автора."""
    post = get_object_or_404(Post, pk=post_id)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:index')
    form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
@require_POST
def add_comment(request, post_id):
    """Связать новый комментарий с автором и доступной публикацией."""
    post = visible_post_or_404(request, post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render_post(request, post, form)


@login_required
def edit_comment(request, post_id, comment_id):
    """Разрешить автору исправить текст своего комментария."""
    post = visible_post_or_404(request, post_id)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)
    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    form = CommentForm(
        request.POST if request.method == 'POST' else None,
        instance=comment,
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(
        request, 'blog/comment.html', {'form': form, 'comment': comment}
    )


@login_required
def delete_comment(request, post_id, comment_id):
    """После подтверждения удалить собственный комментарий."""
    post = visible_post_or_404(request, post_id)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)
    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})

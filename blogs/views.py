from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def home(request):
    """Public home page: all posts in chronological order (oldest first)."""
    posts = BlogPost.objects.select_related("owner").order_by("date_added")
    return render(request, "blogs/home.html", {"posts": posts})


def post_detail(request, post_id):
    """Public detail page for one post."""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=post_id)
    return render(request, "blogs/post_detail.html", {"post": post})


@login_required
def new_post(request):
    """Any registered user may create a post; the author is always request.user."""
    if request.method == "POST":
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, "新章已落墨，静候有缘人翻卷。")
            return redirect(post)
    else:
        form = BlogPostForm()

    return render(
        request,
        "blogs/post_form.html",
        {
            "form": form,
            "page_title": "落笔开新卷",
            "eyebrow": "新章未干",
            "submit_label": "落墨成章",
        },
    )


@login_required
def edit_post(request, post_id):
    """Only the owner of a post may edit it.

    The ownership check runs before the form is created or processed, so a
    non-owner can neither open the edit page nor submit a forged POST.
    """
    post = get_object_or_404(BlogPost, pk=post_id)

    if post.owner != request.user:
        raise PermissionDenied("你只能编辑自己发布的文章。")

    if request.method == "POST":
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "旧章已修订，墨迹未干。")
            return redirect(post)
    else:
        form = BlogPostForm(instance=post)

    return render(
        request,
        "blogs/post_form.html",
        {
            "form": form,
            "post": post,
            "page_title": "修订旧章节",
            "eyebrow": "旧卷重提",
            "submit_label": "封笔存卷",
        },
    )


def register(request):
    """Self-service registration so readers can become authors."""
    if request.user.is_authenticated:
        return redirect("blogs:home")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "名帖已递，欢迎入卷。")
            return redirect("blogs:home")
    else:
        form = UserCreationForm()

    return render(request, "registration/register.html", {"form": form})

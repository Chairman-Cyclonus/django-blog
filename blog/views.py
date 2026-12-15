from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm
from .models import Comment, Post


def published_posts():
    return Post.objects.filter(published_date__lte=timezone.now())


def manageable_posts(user):
    if user.is_staff:
        return Post.objects.all()
    return Post.objects.filter(author=user)


def post_list(request):
    posts = published_posts().annotate(
        comment_count=Count("comments", filter=Q(comments__approved_comment=True))
    ).order_by("-published_date")
    return render(request, "blog/post_list.html", {"posts": posts})


def post_detail(request, pk):
    visible = published_posts()
    if request.user.is_authenticated:
        visible = visible | manageable_posts(request.user)
    post = get_object_or_404(visible, pk=pk)
    can_manage = request.user.is_staff or request.user.pk == post.author_id
    return render(request, "blog/post_detail.html", {
        "post": post,
        "can_manage": can_manage,
        "published": bool(post.published_date and post.published_date <= timezone.now()),
        "comments": post.comments.all() if can_manage else post.approved_comments(),
    })


@login_required
def post_draft_list(request):
    posts = manageable_posts(request.user).filter(
        published_date__isnull=True
    ).order_by("-created_date")
    return render(request, "blog/post_draft_list.html", {"posts": posts})


@login_required
def post_new(request):
    return edit_form(request, Post(author=request.user))


@login_required
def post_edit(request, pk):
    post = get_object_or_404(manageable_posts(request.user), pk=pk)
    return edit_form(request, post)


def edit_form(request, post):
    data = request.POST if request.method == "POST" else None
    form = PostForm(data, instance=post)
    if form.is_valid():
        form.save()
        return redirect("post_detail", pk=post.pk)
    return render(request, "blog/post_edit.html", {"form": form})


@login_required
@require_POST
def post_publish(request, pk):
    drafts = manageable_posts(request.user).filter(published_date__isnull=True)
    post = get_object_or_404(drafts, pk=pk)
    post.publish()
    return redirect("post_detail", pk=pk)


@login_required
@require_POST
def post_remove(request, pk):
    post = get_object_or_404(manageable_posts(request.user), pk=pk)
    post.delete()
    return redirect("post_list")


def add_comment_to_post(request, pk):
    post = get_object_or_404(published_posts(), pk=pk)
    form = CommentForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.save()
        return redirect("post_detail", pk=pk)
    return render(request, "blog/add_comment_to_post.html", {"form": form, "post": post})


@login_required
@require_POST
def comment_approve(request, pk):
    comment = get_object_or_404(Comment, pk=pk, post__in=manageable_posts(request.user))
    comment.approve()
    return redirect("post_detail", pk=comment.post_id)


@login_required
@require_POST
def comment_remove(request, pk):
    comment = get_object_or_404(Comment, pk=pk, post__in=manageable_posts(request.user))
    comment.delete()
    return redirect("post_detail", pk=comment.post_id)

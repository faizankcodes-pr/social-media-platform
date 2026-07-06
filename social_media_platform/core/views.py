from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q

from .forms import RegisterForm, ProfileEditForm, PostForm, CommentForm
from .models import Post, Profile, Follow, Comment


def register_view(request):
    if request.user.is_authenticated:
        return redirect('feed')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('feed')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def feed_view(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Post created successfully!')
            return redirect('feed')
    else:
        form = PostForm()

    following_ids = Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
    posts = Post.objects.filter(
        Q(author_id__in=following_ids) | Q(author=request.user)
    ).select_related('author', 'author__profile').prefetch_related('likes', 'comments__author')

    comment_form = CommentForm()

    suggested_users = User.objects.exclude(
        id__in=list(following_ids) + [request.user.id]
    )[:5]

    return render(request, 'core/feed.html', {
        'form': form,
        'posts': posts,
        'comment_form': comment_form,
        'suggested_users': suggested_users,
    })


@login_required
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=profile_user).select_related('author').prefetch_related('likes', 'comments')
    is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()
    comment_form = CommentForm()

    return render(request, 'core/profile.html', {
        'profile_user': profile_user,
        'posts': posts,
        'is_following': is_following,
        'comment_form': comment_form,
    })


@login_required
def edit_profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            request.user.first_name = form.cleaned_data['first_name']
            request.user.last_name = form.cleaned_data['last_name']
            request.user.save()
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileEditForm(
            instance=profile,
            initial={'first_name': request.user.first_name, 'last_name': request.user.last_name}
        )
    return render(request, 'core/edit_profile.html', {'form': form})


@login_required
def post_detail_view(request, pk):
    post = get_object_or_404(
        Post.objects.select_related('author').prefetch_related('comments__author', 'likes'),
        pk=pk
    )
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            return redirect('post_detail', pk=pk)
    else:
        comment_form = CommentForm()
    return render(request, 'core/post_detail.html', {'post': post, 'comment_form': comment_form})


@login_required
@require_POST
def like_toggle_view(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
    return JsonResponse({'liked': liked, 'total_likes': post.total_likes()})


@login_required
@require_POST
def add_comment_view(request, pk):
    post = get_object_or_404(Post, pk=pk)
    content = request.POST.get('content', '').strip()
    if not content:
        return JsonResponse({'error': 'Comment cannot be empty.'}, status=400)
    comment = Comment.objects.create(post=post, author=request.user, content=content)
    return JsonResponse({
        'author': comment.author.username,
        'content': comment.content,
        'created_at': comment.created_at.strftime('%b %d, %Y %H:%M'),
        'total_comments': post.total_comments(),
    })


@login_required
@require_POST
def follow_toggle_view(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        return JsonResponse({'error': "You can't follow yourself."}, status=400)

    follow_obj = Follow.objects.filter(follower=request.user, following=target_user)
    if follow_obj.exists():
        follow_obj.delete()
        following = False
    else:
        Follow.objects.create(follower=request.user, following=target_user)
        following = True

    return JsonResponse({
        'following': following,
        'follower_count': target_user.profile.follower_count(),
    })


@login_required
@require_POST
def delete_post_view(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.success(request, 'Post deleted.')
    return redirect('feed')

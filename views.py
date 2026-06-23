from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from posts.models import Follow, Post

from .forms import ProfileEditForm, RegisterForm
from .models import Profile


def register(request):
    if request.user.is_authenticated:
        return redirect('feed')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome to SocialHub! Your account is ready.')
            return redirect('feed')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True


def profile_detail(request, username):
    profile = get_object_or_404(Profile, user__username=username)
    posts = Post.objects.filter(author=profile.user).select_related('author__profile')
    is_following = False

    if request.user.is_authenticated and request.user != profile.user:
        is_following = Follow.objects.filter(
            follower=request.user, following=profile.user
        ).exists()

    context = {
        'profile': profile,
        'posts': posts,
        'is_following': is_following,
        'is_own_profile': request.user == profile.user,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit(request):
    profile = request.user.profile

    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileEditForm(instance=profile)

    return render(request, 'accounts/profile_edit.html', {'form': form})


@login_required
@require_POST
def follow_toggle(request, username):
    target = get_object_or_404(User, username=username)

    if target == request.user:
        messages.warning(request, 'You cannot follow yourself.')
        return redirect('profile', username=username)

    follow, created = Follow.objects.get_or_create(
        follower=request.user, following=target
    )
    if not created:
        follow.delete()
        messages.info(request, f'Unfollowed @{username}.')
    else:
        messages.success(request, f'You are now following @{username}.')

    next_url = request.POST.get('next', 'feed')
    if next_url == 'profile':
        return redirect('profile', username=username)
    return redirect('feed')

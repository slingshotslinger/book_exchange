from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render

from .forms import ProfileUpdateForm, SignupForm, StyledAuthenticationForm, UserUpdateForm
from .models import UserProfile


def signup_view(request):
    """Register a new resident account with an optional validated avatar."""
    if request.user.is_authenticated:
        return redirect('books:book_list')

    if request.method == 'POST':
        form = SignupForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.save()

            UserProfile.objects.create(
                user=user,
                room_number=form.cleaned_data.get('room_number', ''),
                avatar=form.cleaned_data.get('avatar'),
            )
            login(request, user)
            messages.success(request, 'Account created successfully. Welcome to the Book Exchange Hub!')
            return redirect('books:book_list')
    else:
        form = SignupForm()

    feature_points = [
        'List your textbooks',
        'Borrow from neighbours',
        'Upload profile avatar',
        'Track all requests',
    ]
    return render(request, 'accounts/signup.html', {'form': form, 'feature_points': feature_points})


class HubLoginView(LoginView):
    """Authenticate an existing resident."""

    template_name = 'accounts/login.html'
    authentication_form = StyledAuthenticationForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f'Welcome back, {form.get_user().username}!')
        return super().form_valid(form)


class HubLogoutView(LogoutView):
    """Log out the current user via POST."""

    def dispatch(self, request, *args, **kwargs):
        if request.method == 'POST' and request.user.is_authenticated:
            messages.info(request, 'You have been logged out.')
        return super().dispatch(request, *args, **kwargs)


@login_required
def profile_view(request):
    """Allow authenticated users to manage only their own profile and avatar."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(
        request,
        'accounts/profile.html',
        {
            'user_form': user_form,
            'profile_form': profile_form,
            'profile': profile,
        },
    )

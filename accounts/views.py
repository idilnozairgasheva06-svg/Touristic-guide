from datetime import date

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from bookings.models import Booking
from tours.models import Review
import secrets
from .backends import find_user
from .forms import CodeForm, LoginForm, NewPasswordForm, PasswordResetForm, ProfileForm, RegisterForm
from .models import User
from .utils import is_code_right, send_code



def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            # create_user() hashes the password. is_active=False: can't log in yet
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password1'],
                is_active=False,
            )
            if not send_code(user, 'Confirm your email'):
                messages.error(request, 'We could not send the email. Press "Send a new code" to try again.')
            return redirect('verify-code', pk=user.pk)
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def verify_code(request, pk):
    user = get_object_or_404(User, pk=pk, is_active=False)

    if request.method == 'POST':
        form = CodeForm(request.POST)
        if form.is_valid():
            if is_code_right(user, form.cleaned_data['code']):
                user.is_active = True
                user.save()
                user.codes.all().delete()  # one code works only one time
                login(request, user)
                messages.success(request, f'Welcome to TourGo, {user.username}!')
                return redirect('home')
            form.add_error('code', 'The code is wrong or too old.')
    else:
        form = CodeForm()

    return render(request, 'accounts/verify_code.html', {'form': form, 'new_user': user})


def resend_code(request, pk):
    user = get_object_or_404(User, pk=pk, is_active=False)
    if send_code(user, 'Confirm your email'):
        messages.success(request, 'We sent a new code.')
    else:
        messages.error(request, 'We could not send the email. Try again later.')
    return redirect('verify-code', pk=user.pk)

def login_view(request):
    next_url = request.POST.get('next') or request.GET.get('next', '')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            login_text = form.cleaned_data['login']
            password = form.cleaned_data['password']

            user = authenticate(request, username=login_text, password=password)
            if user is not None:
                login(request, user)
                if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                    return redirect(next_url)
                return redirect('home')

            user = find_user(login_text)
            if user and not user.is_active and user.check_password(password):
                messages.error(request, 'First confirm your email with the code.')
                return redirect('verify-code', pk=user.pk)

            form.add_error(None, 'Wrong email / username or password.')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


@require_POST
@login_required
def logout_view(request):
    logout(request)
    return redirect('home')

def password_reset(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            user = User.objects.filter(email__iexact=form.cleaned_data['email'], is_active=True).first()
            if user is None:
                form.add_error('email', 'There is no active user with this email.')
            elif not send_code(user, 'Reset your password'):
                form.add_error('email', 'We could not send the email. Try again later.')
            else:
                return redirect('password-reset-confirm', pk=user.pk)
    else:
        form = PasswordResetForm()

    return render(request, 'accounts/password_reset.html', {'form': form})


def password_reset_confirm(request, pk):
    user = get_object_or_404(User, pk=pk, is_active=True)

    if request.method == 'POST':
        form = NewPasswordForm(request.POST, user=user)
        if form.is_valid():
            if is_code_right(user, form.cleaned_data['code']):
                # set_password() hashes the password. Never write user.password = '...'
                user.set_password(form.cleaned_data['password1'])
                user.save()
                user.codes.all().delete()
                messages.success(request, 'The password is changed. Now log in.')
                return redirect('login')
            form.add_error('code', 'The code is wrong or too old.')
    else:
        form = NewPasswordForm(user=user)

    return render(request, 'accounts/password_reset_confirm.html', {'form': form})


# ---------- Profile ----------

@login_required
def profile(request):
    user = request.user
    rating = Review.objects.filter(tour__guide=user).aggregate(avg=Avg('rating'))
    context = {
        'tours_count': user.tours.count(),
        'bookings_count': user.bookings.count(),
        'favorites_count': user.favorites.count(),
        'avg_rating': rating['avg'],
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit(request):
    if request.method == 'POST':
        user = User.objects.get(pk=request.user.pk)
        form = ProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile saved.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'accounts/profile_edit.html', {'form': form})

# ---------- Public page of a guide ----------

def guide_detail(request, pk):
    guide = get_object_or_404(User, pk=pk)

    reviews = Review.objects.filter(tour__guide=guide)
    rating = reviews.aggregate(avg=Avg('rating'), count=Count('id'))
    travelers = Booking.objects.filter(tour__guide=guide, status='confirmed').aggregate(total=Sum('people'))

    upcoming_tours = (
        guide.tours.filter(start_date__gte=date.today(), is_open=True)
        .select_related('category', 'guide')
        .order_by('start_date')
    )

    context = {
        'guide': guide,
        'tours_count': guide.tours.count(),
        'travelers': travelers['total'] or 0,  # Sum gives None if there are no bookings
        'rating': rating,
        'upcoming_tours': upcoming_tours,
        'last_reviews': reviews.select_related('author', 'tour').order_by('-created_at')[:5],
    }
    return render(request, 'accounts/guide_detail.html', context)
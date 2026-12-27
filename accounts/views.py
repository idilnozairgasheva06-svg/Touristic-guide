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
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




from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.utils import send_email
from tours.models import Tour
from tours.views import get_tour_context

from .forms import BookingForm
from .models import Booking



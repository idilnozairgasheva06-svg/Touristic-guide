from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.utils import send_email
from tours.models import Tour
from tours.views import get_tour_context

from .forms import BookingForm
from .models import Booking


@require_POST
@login_required
def booking_create(request, pk):
    tour = get_object_or_404(Tour.objects.select_related('category', 'guide'), pk=pk)

    error = None
    if tour.guide == request.user:
        error = 'You can\'t book your own tour.'
    elif not tour.is_open:
        error = 'The guide closed booking for this tour.'
    elif tour.is_finished():
        error = 'This tour is finished.'
    elif Booking.objects.filter(user=request.user, tour=tour).exclude(status='cancelled').exists():
        error = 'You already have a booking for this tour.'
    if error:
        messages.error(request, error)
        return redirect('tour-detail', pk=tour.pk)

    form = BookingForm(request.POST)
    if form.is_valid():
        seats_left = tour.seats_left()
        if form.cleaned_data['people'] > seats_left:
            form.add_error('people', f'Only {seats_left} seats left.')
        else:
            booking = form.save(commit=False)
            booking.user = request.user
            booking.tour = tour
            booking.save()  # the status is "pending" by default
            send_email(tour.guide.email, 'New booking on TourGo',
                       f'{request.user.username} booked {booking.people} seats for "{tour.title}".')
            messages.success(request, 'Booked! Now wait for the guide to confirm.')
            return redirect('my-bookings')

    return render(request, 'tours/tour_detail.html', get_tour_context(request, tour, booking_form=form))


@login_required
def my_bookings(request):
    # select_related: tour and guide come in the same query (no N+1)
    bookings = (
        Booking.objects.filter(user=request.user)
        .select_related('tour', 'tour__guide')
        .order_by('-created_at')
    )
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})


@require_POST
@login_required
def booking_cancel(request, pk):
    # Not my booking, or not pending -> 404
    booking = get_object_or_404(Booking, pk=pk, user=request.user, status='pending')
    booking.status = 'cancelled'
    booking.save()
    messages.success(request, 'Booking cancelled.')
    return redirect('my-bookings')

# ---------- For guides ----------

@login_required
def guide_bookings(request):
    bookings = (
        Booking.objects.filter(tour__guide=request.user)
        .select_related('tour', 'user')
        .order_by('-created_at')
    )

    status = request.GET.get('status', '')
    if status in ['pending', 'confirmed', 'cancelled']:
        bookings = bookings.filter(status=status)
    else:
        status = ''

    context = {'bookings': bookings, 'status': status, 'tabs': Booking.STATUS_CHOICES}
    return render(request, 'bookings/guide_bookings.html', context)


@require_POST
@login_required
def booking_status(request, pk):
    booking = get_object_or_404(Booking, pk=pk, tour__guide=request.user, status='pending')

    new_status = request.POST.get('status')
    if new_status in ['confirmed', 'cancelled']:
        booking.status = new_status
        booking.save()
        text = booking.get_status_display().lower()  # "confirmed" or "cancelled"
        send_email(booking.user.email, 'Your TourGo booking', f'"{booking.tour.title}": your booking is {text}.')
        messages.success(request, f'Booking {text}.')
    else:
        messages.error(request, 'Wrong status.')
    return redirect('guide-bookings')
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Count, F, Max, Min, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import CITY_CHOICES, User
from bookings.forms import BookingForm
from bookings.models import Booking

from .forms import ReviewForm, TourFilterForm, TourForm
from .models import Category, Favorite, Review, Tour


def get_upcoming_tours():
    """Open tours that start today or later. Many pages need them."""
    # select_related takes the category and the guide in the SAME query (no N+1)
    return Tour.objects.filter(start_date__gte=date.today(), is_open=True).select_related('category', 'guide')


# ---------- Pages for everyone ----------

def home(request):
    context = {
        'nearest_tours': get_upcoming_tours().order_by('start_date')[:6],
        'popular_tours': get_upcoming_tours().order_by('-views')[:4],
        # annotate adds a new number to EVERY category: category.tours_count
        'categories': Category.objects.annotate(tours_count=Count('tours')),
    }
    return render(request, 'tours/home.html', context)


def tour_list(request):
    tours = get_upcoming_tours()
    form = TourFilterForm(request.GET)
    form.is_valid()  # after this line form.cleaned_data has all the good values
    data = form.cleaned_data

    # Every "if" makes the list smaller, so all filters work together
    if data.get('q'):
        tours = tours.filter(title__icontains=data['q'])
    if data.get('category'):
        tours = tours.filter(category=data['category'])
    if data.get('city'):
        tours = tours.filter(city=data['city'])
    if data.get('price_min') is not None:
        tours = tours.filter(price__gte=data['price_min'])
    if data.get('price_max') is not None:
        tours = tours.filter(price__lte=data['price_max'])
    if data.get('max_days'):
        tours = tours.filter(days__lte=data['max_days'])
    if data.get('date_from'):
        tours = tours.filter(start_date__gte=data['date_from'])

    # aggregate goes AFTER all filters, so the numbers follow the filters
    stats = tours.aggregate(
        count=Count('id'),
        min_price=Min('price'),
        max_price=Max('price'),
        avg_price=Avg('price'),
        avg_days=Avg('days'),
    )

    # 'id' is second: tours with the same price always stay in the same order
    tours = tours.order_by(data.get('sort') or 'start_date', 'id')

    # 12 tours on one page
    page = Paginator(tours, 12).get_page(request.GET.get('page'))

    # All filters without "page". The links to page 2, 3... need them
    params = request.GET.copy()
    params.pop('page', None)

    context = {'form': form, 'page': page, 'stats': stats, 'params': params.urlencode()}
    return render(request, 'tours/tour_list.html', context)


def get_tour_context(request, tour, booking_form=None, review_form=None):
    """
    Everything that the page tour_detail.html needs.
    Three views use it: tour_detail, booking_create and review_create.
    The last two send their form with errors, so the errors are shown on the tour page.
    """
    user = request.user
    is_guide = user == tour.guide
    seats_left = tour.seats_left()

    is_favorite = False
    my_booking = None
    can_review = False
    # A guest has no favorites and bookings, so check this only for logged-in users
    if user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=user, tour=tour).exists()
        my_booking = Booking.objects.filter(user=user, tour=tour).exclude(status='cancelled').first()
        has_confirmed = Booking.objects.filter(user=user, tour=tour, status='confirmed').exists()
        has_review = Review.objects.filter(author=user, tour=tour).exists()
        can_review = has_confirmed and not has_review and not is_guide

    can_book = (
        user.is_authenticated and not is_guide and my_booking is None
        and tour.is_open and not tour.is_finished() and seats_left > 0
    )

    # If the form is new, write the phone from the profile into it
    if booking_form is None and can_book:
        booking_form = BookingForm(initial={'people': 1, 'phone': user.phone})

    guide_rating = Review.objects.filter(tour__guide=tour.guide).aggregate(avg=Avg('rating'), count=Count('id'))

    return {
        'tour': tour,
        'is_guide': is_guide,
        'seats_left': seats_left,
        'is_favorite': is_favorite,
        'my_booking': my_booking,
        'can_book': can_book,
        'can_review': can_review,
        'booking_form': booking_form,
        'review_form': review_form or ReviewForm(),
        'rating': tour.reviews.aggregate(avg=Avg('rating'), count=Count('id')),
        'guide_rating': guide_rating,
        'reviews': tour.reviews.select_related('author').order_by('-created_at'),
        'other_tours': get_upcoming_tours().filter(guide=tour.guide).exclude(pk=tour.pk).order_by('start_date')[:4],
    }


def tour_detail(request, pk):
    # F('views') + 1 is counted inside the database.
    # If two people open the page at the same moment, both views are counted
    Tour.objects.filter(pk=pk).update(views=F('views') + 1)
    tour = get_object_or_404(Tour.objects.select_related('category', 'guide'), pk=pk)
    return render(request, 'tours/tour_detail.html', get_tour_context(request, tour))


def categories(request):
    context = {
        'categories': Category.objects.annotate(tours_count=Count('tours'), avg_price=Avg('tours__price')),
    }
    return render(request, 'tours/categories.html', context)


def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    tours = (
        category.tours.filter(start_date__gte=date.today(), is_open=True)
        .select_related('category', 'guide')
        .order_by('start_date')
    )
    return render(request, 'tours/category_detail.html', {'category': category, 'tours': tours})


# ---------- Create, update, delete ----------

@login_required
def tour_create(request):
    if request.method == 'POST':
        form = TourForm(request.POST, request.FILES)
        if form.is_valid():
            # commit=False: make the object, but don't save it yet.
            # First I need to say who the guide is
            tour = form.save(commit=False)
            tour.guide = request.user
            tour.save()
            messages.success(request, 'Your tour is published.')
            return redirect('tour-detail', pk=tour.pk)
    else:
        form = TourForm()

    return render(request, 'tours/form.html', {'form': form, 'title': 'Create a tour', 'button': 'Publish tour'})


@login_required
def tour_update(request, pk):
    # guide=request.user: another user gets 404
    tour = get_object_or_404(Tour, pk=pk, guide=request.user)

    if request.method == 'POST':
        form = TourForm(request.POST, request.FILES, instance=tour)
        if form.is_valid():
            form.save()
            messages.success(request, 'Changes saved.')
            return redirect('tour-detail', pk=tour.pk)
    else:
        form = TourForm(instance=tour)

    return render(request, 'tours/form.html', {'form': form, 'title': 'Edit the tour', 'button': 'Save changes'})


@login_required
def tour_delete(request, pk):
    tour = get_object_or_404(Tour, pk=pk, guide=request.user)
    if request.method == 'POST':
        tour.delete()
        messages.success(request, 'Tour deleted.')
        return redirect('my-tours')
    # GET only shows the question "Are you sure?"
    return render(request, 'tours/tour_delete.html', {'tour': tour})


@require_POST
@login_required
def tour_open(request, pk):
    tour = get_object_or_404(Tour, pk=pk, guide=request.user)
    tour.is_open = not tour.is_open  # True -> False, False -> True
    tour.save()
    if tour.is_open:
        messages.success(request, 'Booking is open.')
    else:
        messages.success(request, 'Booking is closed.')
    return redirect('tour-detail', pk=tour.pk)


@login_required
def my_tours(request):
    tours = Tour.objects.filter(guide=request.user)
    stats = tours.aggregate(count=Count('id'), views=Sum('views'), avg_price=Avg('price'))
    travelers = Booking.objects.filter(tour__guide=request.user, status='confirmed').aggregate(total=Sum('people'))

    # tour.seats_left() makes one query for EVERY card (N+1).
    # annotate counts the booked seats of all tours in one query. ~Q means "not"
    tours = tours.select_related('category', 'guide').annotate(
        booked=Sum('bookings__people', filter=~Q(bookings__status='cancelled')),
    ).order_by('-start_date')
    for tour in tours:
        tour.free_seats = tour.seats - (tour.booked or 0)

    context = {'tours': tours, 'stats': stats, 'travelers': travelers['total'] or 0}
    return render(request, 'tours/my_tours.html', context)


# ---------- Favorites ----------

@login_required
def favorites(request):
    my_favorites = (
        Favorite.objects.filter(user=request.user)
        .select_related('tour', 'tour__category', 'tour__guide')
        .order_by('-created_at')
    )
    return render(request, 'tours/favorites.html', {'favorites': my_favorites})


@require_POST
@login_required
def favorite_toggle(request, pk):
    tour = get_object_or_404(Tour, pk=pk)
    if tour.guide == request.user:
        messages.error(request, 'You can\'t save your own tour.')
        return redirect('tour-detail', pk=tour.pk)

    # get_or_create finds the favorite or makes a new one. created = True if it is new
    favorite, created = Favorite.objects.get_or_create(user=request.user, tour=tour)
    if created:
        messages.success(request, 'Saved to favorites.')
    else:
        favorite.delete()
        messages.success(request, 'Removed from favorites.')
    return redirect('tour-detail', pk=tour.pk)


# ---------- Reviews ----------

@require_POST
@login_required
def review_create(request, pk):
    tour = get_object_or_404(Tour.objects.select_related('category', 'guide'), pk=pk)

    # The form is hidden on the page, but a user can still send a POST request.
    # So all rules must be checked here again
    if tour.guide == request.user:
        messages.error(request, 'You can\'t review your own tour.')
        return redirect('tour-detail', pk=tour.pk)
    if not Booking.objects.filter(user=request.user, tour=tour, status='confirmed').exists():
        messages.error(request, 'You can write a review only after a confirmed booking.')
        return redirect('tour-detail', pk=tour.pk)
    if Review.objects.filter(author=request.user, tour=tour).exists():
        messages.error(request, 'You already reviewed this tour.')
        return redirect('tour-detail', pk=tour.pk)

    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.author = request.user
        review.tour = tour
        review.save()
        messages.success(request, 'Thank you! Your review is published.')
        return redirect('tour-detail', pk=tour.pk)

    # The form has errors: show the tour page again with this form
    return render(request, 'tours/tour_detail.html', get_tour_context(request, tour, review_form=form))


@require_POST
@login_required
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk, author=request.user)
    tour_pk = review.tour_id  # remember it before the review is gone
    review.delete()
    messages.success(request, 'Review deleted.')
    return redirect('tour-detail', pk=tour_pk)


# ---------- Statistics ----------

def stats(request):
    confirmed = Booking.objects.filter(status='confirmed')

    # values('city') + annotate = one row for every city: {'city': 'rome', 'total': 5}
    cities = Tour.objects.values('city').annotate(total=Count('id')).order_by('-total')
    city_names = dict(CITY_CHOICES)  # {'rome': 'Rome', 'florence': 'Florence', ...}
    for row in cities:
        row['name'] = city_names[row['city']]

    context = {
        'tours_count': Tour.objects.count(),
        'upcoming_count': Tour.objects.filter(start_date__gte=date.today()).count(),
        'bookings_count': confirmed.count(),
        'travelers': confirmed.aggregate(total=Sum('people'))['total'] or 0,
        'avg_price': Tour.objects.aggregate(avg=Avg('price'))['avg'],
        'categories': Category.objects.annotate(
            tours_count=Count('tours'), avg_price=Avg('tours__price'),
        ).order_by('-tours_count'),
        'cities': cities,
        # __gt=0: only users who have tours, only tours that have reviews
        'top_guides': User.objects.annotate(tours_count=Count('tours')).filter(
            tours_count__gt=0,
        ).order_by('-tours_count')[:5],
        'top_rated': Tour.objects.annotate(
            avg_rating=Avg('reviews__rating'), reviews_count=Count('reviews'),
        ).filter(reviews_count__gt=0).order_by('-avg_rating', '-reviews_count')[:5],
        'most_booked': Tour.objects.annotate(bookings_count=Count('bookings')).filter(
            bookings_count__gt=0,
        ).order_by('-bookings_count')[:5],
    }
    return render(request, 'tours/stats.html', context)

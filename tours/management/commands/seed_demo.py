"""
Fills an empty database with demo data:   python manage.py seed_demo
"""
from datetime import date, timedelta

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from bookings.models import Booking
from tours import demo_data
from tours.models import Category, Favorite, Review, Tour

PHOTOS = settings.BASE_DIR / 'demo_photos'
PASSWORD = 'ciao-italia-27'


class Command(BaseCommand):
    help = 'Add demo categories, users, tours, bookings and reviews'

    def handle(self, *args, **options):
        if Tour.objects.exists():
            print('The database already has tours. Nothing was changed.')
            return

        # I keep the new objects in dictionaries to find them later: users['marco']
        users = {}
        tours = {}

        for name in demo_data.CATEGORIES:
            Category.objects.get_or_create(name=name)

        people = demo_data.GUIDES + demo_data.TRAVELERS
        for number, (username, first_name, last_name, city, phone, bio) in enumerate(people, start=1):
            user = User.objects.create_user(
                username=username, email=f'{username}@example.com', password=PASSWORD,
                first_name=first_name, last_name=last_name, city=city, phone=phone, bio=bio,
                date_joined=timezone.now() - timedelta(days=500 - number * 45),
            )
            with open(PHOTOS / f'avatar_{number}.jpg', 'rb') as photo:
                user.avatar.save(f'{username}.jpg', File(photo))
            users[username] = user

        for row in demo_data.TOURS:
            (picture, wiki, title, category, city, guide,
             start_in, days, price, seats, views, description) = row
            tour = Tour(
                title=title, description=description, city=city, days=days, price=price, seats=seats, views=views,
                category=Category.objects.get(name=category),
                guide=users[guide],
                start_date=date.today() + timedelta(days=start_in),
                is_open=picture not in demo_data.CLOSED,
            )
            with open(PHOTOS / f'{picture}.jpg', 'rb') as photo:
                # photo.save() copies the file to media/tours/ and saves the tour too
                tour.photo.save(f'{picture}.jpg', File(photo))
            tours[picture] = tour

        for picture, username, people_count, status in demo_data.BOOKINGS:
            Booking.objects.create(
                tour=tours[picture], user=users[username], people=people_count,
                phone=users[username].phone, status=status,
            )
        for picture, username, rating, text in demo_data.REVIEWS:
            Review.objects.create(tour=tours[picture], author=users[username], rating=rating, text=text)
        for username, picture in demo_data.FAVORITES:
            Favorite.objects.create(user=users[username], tour=tours[picture])

        print(f'Done: {len(tours)} tours, {len(users)} users.')
        print(f'Log in as a guide (marco) or a traveler (malika). The password: {PASSWORD}')

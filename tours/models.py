from datetime import date

from django.conf import settings
from django.db import models
from django.db.models import Sum

from accounts.models import CITY_CHOICES


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Tour(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    # PROTECT: you can't delete a category while it has tours
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='tours')
    guide = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tours')
    city = models.CharField(max_length=20, choices=CITY_CHOICES)
    start_date = models.DateField()
    days = models.PositiveSmallIntegerField()
    price = models.PositiveIntegerField()  # for one person, in euros
    seats = models.PositiveSmallIntegerField()  # max number of people
    photo = models.ImageField(upload_to='tours/')
    is_open = models.BooleanField(default=True)  # False = the guide closed booking
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def booked_seats(self):
        # all bookings except the cancelled ones
        result = self.bookings.exclude(status='cancelled').aggregate(total=Sum('people'))
        return result['total'] or 0

    def seats_left(self):
        return self.seats - self.booked_seats()

    def is_finished(self):
        return self.start_date < date.today()

    def __str__(self):
        return self.title


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # The database itself doesn't allow to save the same tour twice
        unique_together = ['user', 'tour']

    def __str__(self):
        return f'{self.user} saved {self.tour}'


class Review(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='reviews')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')])
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # One user = one review for one tour
        unique_together = ['tour', 'author']

    def __str__(self):
        return f'{self.author} gave {self.rating} to {self.tour}'

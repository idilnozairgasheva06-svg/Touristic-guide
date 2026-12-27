from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

CITY_CHOICES = [
    ('rome', 'Rome'),
    ('florence', 'Florence'),
    ('venice', 'Venice'),
    ('milan', 'Milan'),
    ('naples', 'Naples'),
    ('turin', 'Turin'),
    ('bologna', 'Bologna'),
    ('verona', 'Verona'),
    ('pisa', 'Pisa'),
    ('palermo', 'Palermo'),
    ('other', 'Other'),
]


class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=13, blank=True)
    city = models.CharField(max_length=20, choices=CITY_CHOICES, blank=True)
    avatar = models.ImageField(upload_to='demo-photos/', blank=True)
    bio = models.TextField(blank=True)

    def pending_bookings_count(self):
        from bookings.models import Booking 
        return Booking.objects.filter(tour__guide=self, status='pending').count()

    def __str__(self):
        return self.username


class EmailCode(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(minutes=10)

    def __str__(self):
        return f'{self.user.username}: {self.code}'

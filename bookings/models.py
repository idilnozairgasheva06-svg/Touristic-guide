from django.conf import settings
from django.db import models

from tours.models import Tour


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Waiting'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]

    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='bookings')
    # user = the traveler. The guide is booking.tour.guide
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    people = models.PositiveSmallIntegerField()  # how many seats
    phone = models.CharField(max_length=13)  # so the guide can call
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return self.people * self.tour.price

    def __str__(self):
        return f'{self.user}: {self.tour} ({self.people})'

from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['tour', 'user', 'people', 'phone', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['tour__title', 'user__username']

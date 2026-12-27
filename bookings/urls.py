from django.urls import path

from . import views

urlpatterns = [
    path('booking-create/<int:pk>/', views.booking_create, name='booking-create'),
    path('my-bookings/', views.my_bookings, name='my-bookings'),
    path('booking-cancel/<int:pk>/', views.booking_cancel, name='booking-cancel'),
    path('guide-bookings/', views.guide_bookings, name='guide-bookings'),
    path('booking-status/<int:pk>/', views.booking_status, name='booking-status'),
]

from django.contrib import admin

from .models import Category, Favorite, Review, Tour


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ['title', 'guide', 'category', 'city', 'start_date', 'price', 'seats', 'is_open']
    list_filter = ['category', 'city', 'is_open']
    search_fields = ['title']


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'tour', 'created_at']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['tour', 'author', 'rating', 'created_at']
    list_filter = ['rating']

from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('tours/', views.tour_list, name='tour-list'),
    path('tour/<int:pk>/', views.tour_detail, name='tour-detail'),
    path('tour-create/', views.TourCreate.as_view(), name='tour-create'),
    path('tour-update/<int:pk>/', views.UpdateTour.as_view(), name='tour-update'),
    path('tour-delete/<int:pk>/', views.DeleteTour.as_view(), name='tour-delete'),
    path('tour-open/<int:pk>/', views.tour_open, name='tour-open'),
    path('my-tours/', views.my_tours, name='my-tours'),
    path('favorites/', views.FavoritesView.as_view(), name='favorites'),
    path('favorite-toggle/<int:pk>/', views.favorite_toggle, name='favorite-toggle'),
    path('categories/', views.categories, name='categories'),
    path('category/<int:pk>/', views.category_detail, name='category-detail'),
    path('stats/', views.stats, name='stats'),
    path('review-create/<int:pk>/', views.review_create, name='review-create'),
    path('review-delete/<int:pk>/', views.review_delete, name='review-delete'),
]

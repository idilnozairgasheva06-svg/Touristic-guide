from django.urls import path

from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('verify-code/<int:pk>/', views.verify_code, name='verify-code'),
    path('resend-code/<int:pk>/', views.resend_code, name='resend-code'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('password-reset/', views.password_reset, name='password-reset'),
    path('password-reset-confirm/<int:pk>/', views.password_reset_confirm, name='password-reset-confirm'),
    path('profile/', views.profile, name='profile'),
    path('profile-edit/', views.profile_edit, name='profile-edit'),
    path('guide/<int:pk>/', views.guide_detail, name='guide-detail'),
]

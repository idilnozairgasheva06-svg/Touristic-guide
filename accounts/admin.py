from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import EmailCode, User


@admin.register(User)
class MyUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'phone', 'city', 'is_active', 'is_staff']
    list_filter = ['city', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'phone']
    fieldsets = UserAdmin.fieldsets + (
        ('TourGo', {'fields': ('phone', 'city', 'avatar', 'bio')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('TourGo', {'fields': ('email', 'phone', 'city')}),
    )


@admin.register(EmailCode)
class EmailCodeAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'created_at']
    search_fields = ['user__username']

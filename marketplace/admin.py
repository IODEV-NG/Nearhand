from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Booking, Service, User


@admin.register(User)
class AccountAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Role", {"fields": ("is_provider",)}),)
    list_display = ("username", "email", "is_provider", "is_staff")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "provider", "category", "city", "price", "is_active")
    list_filter = ("category", "city", "is_active")
    search_fields = ("title",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("service", "customer", "start", "status")
    list_filter = ("status",)

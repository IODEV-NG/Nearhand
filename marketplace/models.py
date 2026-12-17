from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class User(AbstractUser):
    is_provider = models.BooleanField(default=False)


class Service(models.Model):
    class Category(models.TextChoices):
        CLEANING = "cleaning", "Cleaning"
        PLUMBING = "plumbing", "Plumbing"
        ELECTRICAL = "electrical", "Electrical"
        BEAUTY = "beauty", "Beauty"
        TUTORING = "tutoring", "Tutoring"
        REPAIRS = "repairs", "Repairs"

    provider = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="services")
    title = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=Category.choices, db_index=True)
    city = models.CharField(max_length=60, db_index=True)
    description = models.TextField(max_length=1500)
    price = models.PositiveIntegerField(help_text="Price in naira")
    duration_minutes = models.PositiveSmallIntegerField(
        default=60, validators=[MinValueValidator(30), MaxValueValidator(480)])
    is_active = models.BooleanField("Visible to customers", default=True)

    class Meta:
        ordering = ["title", "pk"]

    def __str__(self):
        return self.title

    @property
    def duration_label(self):
        hours, minutes = divmod(self.duration_minutes, 60)
        parts = []
        if hours:
            parts.append(f"{hours} hr")
        if minutes:
            parts.append(f"{minutes} min")
        return " ".join(parts)


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"

    # Bookings in these states occupy the provider's time.
    BLOCKING = [Status.PENDING, Status.ACCEPTED]

    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="bookings")
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    start = models.DateTimeField(db_index=True)
    end = models.DateTimeField()
    address = models.CharField(max_length=200)
    note = models.TextField(max_length=500, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start"]

    def __str__(self):
        return f"{self.service} on {self.start:%d %b %Y %H:%M}"

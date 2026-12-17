from datetime import time, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .booking import create_booking, free_times
from .models import Booking, Service, User


class BookingTests(TestCase):
    def setUp(self):
        self.provider = User.objects.create_user("pro", password="x", is_provider=True)
        self.customer = User.objects.create_user("cus", password="x")
        self.service = Service.objects.create(
            provider=self.provider, title="Cleaning", category="cleaning", city="Zaria",
            description="Deep clean", price=5000, duration_minutes=60)
        self.day = timezone.localdate() + timedelta(days=2)

    def book(self, at):
        return create_booking(self.service, self.customer, self.day, at, "12 Test Road")

    def test_overlap_is_rejected(self):
        self.book(time(10, 0))
        for clash in (time(9, 30), time(10, 0), time(10, 30)):
            with self.assertRaises(ValidationError):
                self.book(clash)
        self.book(time(9, 0))
        self.book(time(11, 0))

    def test_cancelled_booking_frees_the_slot(self):
        booking = self.book(time(10, 0))
        booking.status = Booking.Status.CANCELLED
        booking.save()
        self.assertIn(time(10, 0), free_times(self.service, self.day))

    def test_must_finish_before_closing(self):
        self.assertEqual(free_times(self.service, self.day)[-1], time(17, 0))

    def test_search_filters_by_city(self):
        self.assertContains(self.client.get(reverse("home"), {"city": "zaria"}), "Cleaning</h2>")
        self.assertNotContains(self.client.get(reverse("home"), {"city": "Lagos"}), "Cleaning</h2>")

    def test_customer_can_book_through_the_page(self):
        self.client.force_login(self.customer)
        response = self.client.post(reverse("service_detail", args=[self.service.pk]),
                                    {"date": self.day.isoformat(), "time": "10:00", "address": "12 Test Road"})
        self.assertRedirects(response, reverse("dashboard"))
        self.assertEqual(Booking.objects.count(), 1)

    def test_service_detail_page_renders(self):
        self.client.force_login(self.customer)
        response = self.client.get(reverse("service_detail", args=[self.service.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h1>Cleaning</h1>", html=True)
        self.assertContains(response, "booking.js")

    def test_only_the_provider_can_accept(self):
        booking = self.book(time(10, 0))
        url = reverse("booking_action", args=[booking.pk, "accept"])
        self.client.force_login(self.customer)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(self.provider)
        self.client.post(url)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.ACCEPTED)

    def test_bad_slot_date_returns_400(self):
        url = reverse("slots", args=[self.service.pk])
        self.assertEqual(self.client.get(url, {"date": "2026-13-45"}).status_code, 400)

    def test_dashboard_pages_render(self):
        self.book(time(10, 0))
        for user in (self.customer, self.provider):
            self.client.force_login(user)
            self.assertContains(self.client.get(reverse("dashboard")), "Cleaning")

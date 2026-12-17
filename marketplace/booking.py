"""Booking rules, kept out of the views so they are easy to test."""
from datetime import datetime, time, timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Booking, User

OPENS = time(8, 0)
CLOSES = time(18, 0)
STEP = timedelta(minutes=30)


def all_start_times():
    current = datetime.combine(datetime.min, OPENS)
    last = datetime.combine(datetime.min, CLOSES) - STEP
    while current <= last:
        yield current.time()
        current += STEP


def free_times(service, day):
    """Start times on `day` that fit in opening hours and clash with nothing."""
    closes = timezone.make_aware(datetime.combine(day, CLOSES))
    opens = timezone.make_aware(datetime.combine(day, OPENS))
    busy = list(Booking.objects.filter(
        service__provider=service.provider_id, status__in=Booking.BLOCKING,
        start__lt=closes, end__gt=opens,
    ).values_list("start", "end"))
    length = timedelta(minutes=service.duration_minutes)
    now = timezone.now()
    free = []
    for t in all_start_times():
        start = timezone.make_aware(datetime.combine(day, t))
        end = start + length
        if start > now and end <= closes and not any(s < end and e > start for s, e in busy):
            free.append(t)
    return free


@transaction.atomic
def create_booking(service, customer, day, start_time, address, note=""):
    # Lock the provider row so two requests cannot take the same slot (PostgreSQL).
    User.objects.select_for_update().get(pk=service.provider_id)
    if start_time not in free_times(service, day):
        raise ValidationError("That time is not available. Please pick another.")
    start = timezone.make_aware(datetime.combine(day, start_time))
    return Booking.objects.create(
        service=service, customer=customer, start=start,
        end=start + timedelta(minutes=service.duration_minutes),
        address=address, note=note,
    )

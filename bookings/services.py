"""Правила занятости автомобилей. Используются и в бронировании, и в каталоге.

Бронь занимает все даты от start_date до end_date включительно.
Поэтому две брони на один и тот же день, либо встык (одна заканчивается в день, когда начинается другая),
считаются конфликтом.
"""
from .models import Booking

ACTIVE_STATUSES = ["new", "confirmed"]


def overlapping_bookings(start, end):
    return Booking.objects.filter(
        status__in=ACTIVE_STATUSES,
        start_date__lte=end,
        end_date__gte=start,
    )


def busy_car_ids(start, end):
    return overlapping_bookings(start, end).values_list("car_id", flat=True)


def rental_days(start, end):
    return max((end - start).days, 1)

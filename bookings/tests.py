from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from cars.models import Car
from .models import Booking
from .services import busy_car_ids, rental_days

User = get_user_model()


class BookingRulesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("client", password="x-pass-123")
        self.other = User.objects.create_user("other", password="x-pass-123")
        self.car = Car.objects.create(brand="Toyota", model="Camry", price_per_day=Decimal("18000"))
        self.day = timezone.localdate() + timedelta(days=10)

    def _book(self, start, end, user=None, status="new"):
        return Booking.objects.create(
            user=user or self.user, car=self.car, start_date=start, end_date=end,
            total_price=Decimal("18000"), status=status,
        )

    def test_one_day_booking_blocks_same_day(self):
        self._book(self.day, self.day)
        self.assertIn(self.car.pk, busy_car_ids(self.day, self.day))

    def test_partial_overlap_is_busy(self):
        self._book(self.day, self.day + timedelta(days=3))
        self.assertIn(self.car.pk, busy_car_ids(self.day + timedelta(days=2), self.day + timedelta(days=5)))

    def test_cancelled_booking_does_not_block(self):
        self._book(self.day, self.day + timedelta(days=3), status="cancelled")
        self.assertNotIn(self.car.pk, busy_car_ids(self.day, self.day + timedelta(days=3)))

    def test_end_before_start_is_rejected_by_database(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self._book(self.day + timedelta(days=2), self.day)

    def test_rental_days_minimum_one(self):
        self.assertEqual(rental_days(self.day, self.day), 1)
        self.assertEqual(rental_days(self.day, self.day + timedelta(days=4)), 4)


class BookingViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("client", password="x-pass-123")
        self.other = User.objects.create_user("other", password="x-pass-123")
        self.car = Car.objects.create(brand="Toyota", model="Camry", price_per_day=Decimal("18000"))
        self.start = timezone.localdate() + timedelta(days=10)
        self.end = self.start + timedelta(days=2)

    def _post(self, user, start, end):
        self.client.force_login(user)
        return self.client.post(reverse("booking_create", args=[self.car.pk]), {
            "start_date": start.isoformat(), "end_date": end.isoformat(), "customer_note": "",
        })

    def test_booking_is_created_with_server_side_price(self):
        self._post(self.user, self.start, self.end)
        booking = Booking.objects.get()
        self.assertEqual(booking.total_price, Decimal("18000") * 2)

    def test_second_overlapping_booking_is_refused(self):
        self._post(self.user, self.start, self.end)
        self._post(self.other, self.start, self.start)
        self.assertEqual(Booking.objects.count(), 1)

    def test_same_day_double_booking_is_refused(self):
        self._post(self.user, self.start, self.start)
        self._post(self.other, self.start, self.start)
        self.assertEqual(Booking.objects.count(), 1)

    def test_guest_is_redirected_to_login(self):
        response = self.client.post(reverse("booking_create", args=[self.car.pk]), {
            "start_date": self.start.isoformat(), "end_date": self.end.isoformat(),
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Booking.objects.count(), 0)

    def test_only_owner_can_cancel(self):
        booking = Booking.objects.create(user=self.user, car=self.car, start_date=self.start,
                                         end_date=self.end, total_price=Decimal("36000"))
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(reverse("booking_cancel", args=[booking.pk])).status_code, 404)
        booking.refresh_from_db()
        self.assertEqual(booking.status, "new")

    def test_owner_can_cancel_future_booking(self):
        booking = Booking.objects.create(user=self.user, car=self.car, start_date=self.start,
                                         end_date=self.end, total_price=Decimal("36000"))
        self.client.force_login(self.user)
        self.client.post(reverse("booking_cancel", args=[booking.pk]))
        booking.refresh_from_db()
        self.assertEqual(booking.status, "cancelled")

    def test_review_only_for_completed_booking(self):
        booking = Booking.objects.create(user=self.user, car=self.car, start_date=self.start,
                                         end_date=self.end, total_price=Decimal("36000"), status="new")
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("review_create", args=[booking.pk])).status_code, 404)

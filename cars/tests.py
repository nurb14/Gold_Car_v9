from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Avg
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking, Review
from cars.models import Car
from cars.validators import validate_image

User = get_user_model()


class CarVisibilityTests(TestCase):
    def setUp(self):
        self.visible = Car.objects.create(brand="Toyota", model="Camry", price_per_day=Decimal("18000"), available=True)
        self.hidden = Car.objects.create(brand="Kia", model="Cerato", price_per_day=Decimal("15000"), available=False)
        self.staff = User.objects.create_user("manager", password="x-pass-123", is_staff=True)

    def test_catalog_hides_unavailable_cars(self):
        response = self.client.get(reverse("car_list"))
        self.assertContains(response, "Camry")
        self.assertNotContains(response, "Cerato")

    def test_unavailable_car_page_is_404_for_guests(self):
        response = self.client.get(reverse("car_detail", args=[self.hidden.pk]))
        self.assertEqual(response.status_code, 404)

    def test_unavailable_car_page_is_visible_to_staff(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("car_detail", args=[self.hidden.pk]))
        self.assertEqual(response.status_code, 200)


class RatingTests(TestCase):
    def test_average_rating_uses_reviews(self):
        car = Car.objects.create(brand="Hyundai", model="Tucson", price_per_day=Decimal("22000"))
        user = User.objects.create_user("client", password="x-pass-123")
        for rating in (5, 4):
            booking = Booking.objects.create(
                user=user, car=car, start_date=timezone.localdate(), end_date=timezone.localdate(),
                total_price=Decimal("22000"), status="completed",
            )
            Review.objects.create(booking=booking, user=user, car=car, rating=rating)
        self.assertEqual(Car.objects.get(pk=car.pk).rating, 4.5)
        annotated = Car.objects.annotate(avg_rating=Avg("reviews__rating")).get(pk=car.pk)
        self.assertEqual(annotated.rating, 4.5)


class ImageValidationTests(TestCase):
    def test_rejects_non_image_content_with_image_extension(self):
        fake = SimpleUploadedFile("photo.jpg", b"this is not an image", content_type="image/jpeg")
        with self.assertRaises(ValidationError):
            validate_image(fake)

    def test_rejects_oversized_file(self):
        big = SimpleUploadedFile("big.jpg", b"0" * (5 * 1024 * 1024 + 1), content_type="image/jpeg")
        with self.assertRaises(ValidationError):
            validate_image(big)


class AdminAccessTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user("client", password="x-pass-123")
        self.staff = User.objects.create_user("manager", password="x-pass-123", is_staff=True)

    def test_dashboard_redirects_guests_and_clients(self):
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)
        self.client.force_login(self.client_user)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)

    def test_dashboard_open_for_staff(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)

    def test_clients_page_open_only_for_staff(self):
        self.client.force_login(self.client_user)
        self.assertEqual(self.client.get(reverse("admin_users")).status_code, 302)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse("admin_users")).status_code, 200)

    def test_revenue_counts_only_paid_bookings(self):
        car = Car.objects.create(brand="Kia", model="Cerato", price_per_day=Decimal("1000"))
        today = timezone.localdate()
        Booking.objects.create(user=self.client_user, car=car, start_date=today, end_date=today,
                               total_price=Decimal("1000"), status="confirmed", payment_status="pending")
        Booking.objects.create(user=self.client_user, car=car, start_date=today + timedelta(days=5),
                               end_date=today + timedelta(days=5), total_price=Decimal("2000"),
                               status="confirmed", payment_status="paid")
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["revenue"], Decimal("2000"))


class HomePageTests(TestCase):
    def test_home_shows_live_stats_from_database(self):
        Car.objects.create(brand="A", model="B", price_per_day=Decimal("9000"), available=True)
        Car.objects.create(brand="C", model="D", price_per_day=Decimal("1000"), available=False)
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["available_count"], 1)
        self.assertEqual(response.context["min_price"], Decimal("9000"))
        self.assertIsNone(response.context["avg_rating"])

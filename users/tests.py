from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class RegistrationTests(TestCase):
    def test_registration_creates_logged_in_client(self):
        response = self.client.post(reverse("register"), {
            "username": "newclient",
            "password1": "Sup3r-secret-pass",
            "password2": "Sup3r-secret-pass",
        })
        self.assertRedirects(response, reverse("car_list"))
        user = User.objects.get(username="newclient")
        self.assertFalse(user.is_staff)

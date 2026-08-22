from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from apps.users.models import CustomUser


class UserRegistrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.valid_payload = {
            "email": "amira.test@example.com",
            "first_name": "Amira",
            "last_name": "Ben Salah",
            "phone": "+21620123456",
            "cin": "12345678",
            "governorate": "Tunis",
            "password": "StrongPass123!",
            "password_confirm": "StrongPass123!",
        }

    def test_register_passenger_success(self):
        response = self.client.post(reverse("v1:users:register"), self.valid_payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data["success"])
        self.assertTrue(CustomUser.objects.filter(email=self.valid_payload["email"]).exists())

    def test_register_password_mismatch(self):
        payload = {**self.valid_payload, "password_confirm": "different"}
        response = self.client.post(reverse("v1:users:register"), payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_invalid_cin(self):
        payload = {**self.valid_payload, "cin": "123"}
        response = self.client.post(reverse("v1:users:register"), payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_invalid_phone(self):
        payload = {**self.valid_payload, "phone": "0000"}
        response = self.client.post(reverse("v1:users:register"), payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class MeEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = CustomUser.objects.create_user(
            email="karim@example.com",
            password="StrongPass123!",
            first_name="Karim",
            last_name="Trabelsi",
            phone="+21625123456",
            cin="87654321",
        )

    def test_me_requires_authentication(self):
        response = self.client.get(reverse("v1:users:me"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_me_authenticated(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse("v1:users:me"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["email"], self.user.email)

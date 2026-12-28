from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

User = get_user_model()


class UserAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register(self):
        response = self.client.post(
            "/api/register/",
            {
                "email": "reg@example.com",
                "username": "reguser",
                "password": "password123",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(email="reg@example.com").exists())

    def test_token_obtain(self):
        User.objects.create_user(
            email="token@example.com",
            username="tokenuser",
            password="password123",
        )
        response = self.client.post(
            "/api/token/",
            {"email": "token@example.com", "password": "password123"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_token_invalid(self):
        response = self.client.post(
            "/api/token/",
            {"email": "none@example.com", "password": "wrong"},
            format="json",
        )
        self.assertEqual(response.status_code, 401)

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from habits.models import Habit

from rest_framework.test import APIClient

User = get_user_model()


class HabitModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            username="testuser",
            password="password123",
        )

    def test_duration_validator(self):
        habit = Habit(
            user=self.user,
            place="дом",
            time="08:00:00",
            action="test",
            duration=200,
        )
        with self.assertRaises(ValidationError):
            habit.full_clean()

    def test_periodicity_validator(self):
        habit = Habit(
            user=self.user,
            place="дом",
            time="08:00:00",
            action="test",
            duration=60,
            periodicity=10,
        )
        with self.assertRaises(ValidationError):
            habit.full_clean()

    def test_reward_and_related_habit_not_allowed(self):
        pleasant = Habit.objects.create(
            user=self.user,
            place="дом",
            time="09:00:00",
            action="приятная",
            is_pleasant=True,
            duration=30,
        )
        habit = Habit(
            user=self.user,
            place="дом",
            time="08:00:00",
            action="test",
            duration=60,
            reward="конфета",
            related_habit=pleasant,
        )
        with self.assertRaises(ValidationError):
            habit.full_clean()

    def test_related_habit_must_be_pleasant(self):
        not_pleasant = Habit.objects.create(
            user=self.user,
            place="дом",
            time="09:00:00",
            action="обычная",
            is_pleasant=False,
            duration=30,
        )
        habit = Habit(
            user=self.user,
            place="дом",
            time="08:00:00",
            action="test",
            duration=60,
            related_habit=not_pleasant,
        )
        with self.assertRaises(ValidationError):
            habit.full_clean()

    def test_pleasant_habit_cannot_have_reward(self):
        habit = Habit(
            user=self.user,
            place="дом",
            time="08:00:00",
            action="приятная",
            is_pleasant=True,
            duration=60,
            reward="конфета",
        )
        with self.assertRaises(ValidationError):
            habit.full_clean()

class HabitAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="api@example.com",
            username="apiuser",
            password="password123",
        )
        self.client.force_authenticate(user=self.user)

    def test_create_habit(self):
        response = self.client.post(
            "/api/habits/",
            {
                "place": "дом",
                "time": "08:00:00",
                "action": "вода",
                "duration": 60,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["user"], self.user.id)

    def test_list_habits_pagination(self):
        for i in range(7):
            Habit.objects.create(
                user=self.user,
                place="дом",
                time="08:00:00",
                action=f"habit{i}",
                duration=60,
            )
        response = self.client.get("/api/habits/?limit=5&offset=0")
        self.assertEqual(response.status_code, 200)
        self.assertIn("count", response.data)
        self.assertEqual(len(response.data["results"]), 5)

    def test_other_user_cannot_edit(self):
        habit = Habit.objects.create(
            user=self.user,
            place="дом",
            time="08:00:00",
            action="вода",
            duration=60,
        )
        other = User.objects.create_user(
            email="other@example.com",
            username="other",
            password="password123",
        )
        self.client.force_authenticate(user=other)
        response = self.client.patch(
            f"/api/habits/{habit.id}/", {"action": "изменено"}, format="json"
        )
        self.assertEqual(response.status_code, 404)

    def test_public_habit_visible_to_others(self):
        Habit.objects.create(
            user=self.user,
            place="дом",
            time="08:00:00",
            action="публичная",
            duration=60,
            is_public=True,
        )
        other = User.objects.create_user(
            email="other2@example.com",
            username="other2",
            password="password123",
        )
        self.client.force_authenticate(user=other)
        response = self.client.get("/api/habits/")
        self.assertEqual(response.status_code, 200)
        actions = [h["action"] for h in response.data["results"]]
        self.assertIn("публичная", actions)

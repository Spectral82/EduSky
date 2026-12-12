from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from lms.models import Course, Lesson, Subscription
from users.models import User


class LessonCRUDTestCase(APITestCase):
    """Тесты CRUD уроков и прав доступа разных групп пользователей."""

    def setUp(self):
        self.owner = User.objects.create_user(email="owner@mail.ru", password="Passw0rd!")
        self.other = User.objects.create_user(email="other@mail.ru", password="Passw0rd!")
        self.moder = User.objects.create_user(email="moder@mail.ru", password="Passw0rd!")

        group, _ = Group.objects.get_or_create(name="moderators")
        self.moder.groups.add(group)

        self.course = Course.objects.create(title="Тестовый курс", owner=self.owner)
        self.lesson = Lesson.objects.create(
            course=self.course,
            title="Тестовый урок",
            video_url="https://youtube.com/watch?v=123",
            owner=self.owner,
        )

    def test_create_lesson_by_owner(self):
        self.client.force_authenticate(user=self.owner)
        data = {
            "course": self.course.pk,
            "title": "Новый урок",
            "video_url": "https://youtube.com/watch?v=456",
        }
        response = self.client.post(reverse("lesson-create"), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lesson.objects.count(), 2)

    def test_create_lesson_rejects_foreign_url(self):
        self.client.force_authenticate(user=self.owner)
        data = {
            "course": self.course.pk,
            "title": "Плохой урок",
            "video_url": "https://udemy.com/course/x",
        }
        response = self.client.post(reverse("lesson-create"), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("youtube.com", str(response.data["video_url"][0]))

    def test_create_lesson_by_moderator_forbidden(self):
        self.client.force_authenticate(user=self.moder)
        data = {
            "course": self.course.pk,
            "title": "Урок модератора",
            "video_url": "https://youtube.com/watch?v=789",
        }
        response = self.client.post(reverse("lesson-create"), data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_lesson_by_moderator_forbidden(self):
        self.client.force_authenticate(user=self.moder)
        response = self.client.delete(reverse("lesson-delete", args=[self.lesson.pk]))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_lesson_by_owner(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.delete(reverse("lesson-delete", args=[self.lesson.pk]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Lesson.objects.filter(pk=self.lesson.pk).exists())

    def test_update_lesson_by_other_user_forbidden(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.patch(
            reverse("lesson-update", args=[self.lesson.pk]),
            {"title": "Взлом"},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_lesson_by_moderator_allowed(self):
        self.client.force_authenticate(user=self.moder)
        response = self.client.patch(
            reverse("lesson-update", args=[self.lesson.pk]),
            {"title": "Обновлено модератором"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_lesson_list_requires_auth(self):
        response = self.client.get(reverse("lesson-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_lesson_list_authorized(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.get(reverse("lesson-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class SubscriptionTestCase(APITestCase):
    """Тесты подписки на обновления курса."""

    def setUp(self):
        self.user = User.objects.create_user(email="sub@mail.ru", password="Passw0rd!")
        self.course = Course.objects.create(title="Курс для подписки", owner=self.user)
        self.url = reverse("subscription-toggle")

    def test_subscribe_adds(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"course_id": self.course.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "подписка добавлена")
        self.assertTrue(
            Subscription.objects.filter(user=self.user, course=self.course).exists()
        )

    def test_subscribe_removes(self):
        Subscription.objects.create(user=self.user, course=self.course)
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"course_id": self.course.pk})
        self.assertEqual(response.data["message"], "подписка удалена")
        self.assertFalse(
            Subscription.objects.filter(user=self.user, course=self.course).exists()
        )

    def test_is_subscribed_in_course_response(self):
        self.client.force_authenticate(user=self.user)
        Subscription.objects.create(user=self.user, course=self.course)
        response = self.client.get(reverse("courses-detail", args=[self.course.pk]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["is_subscribed"])

    def test_subscribe_requires_auth(self):
        response = self.client.post(self.url, {"course_id": self.course.pk})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
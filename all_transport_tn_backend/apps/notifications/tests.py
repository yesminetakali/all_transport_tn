from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from apps.core.constants import NotificationType
from apps.users.models import CustomUser
from apps.notifications.models import Notification
from apps.notifications.tasks import send_pending_notifications, clean_old_notifications


class NotificationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = CustomUser.objects.create_user(
            email="passager@example.com", password="Pass123!",
            first_name="Amira", last_name="B", phone="+21622000005", cin="11117777",
        )
        self.notification = Notification.objects.create(
            user=self.user, type=NotificationType.SYSTEM,
            titre="Bienvenue", message="Bienvenue sur all_transport_tn !",
        )

    def test_list_own_notifications(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse("v1:notifications:notification-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_marquer_lue(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("v1:notifications:notification-marquer-lue", kwargs={"pk": self.notification.id})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_send_pending_notifications_task(self):
        result = send_pending_notifications()
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_sent)
        self.assertIn("1 notification", result)

    def test_clean_old_notifications_task(self):
        from django.utils import timezone
        from datetime import timedelta

        self.notification.is_read = True
        self.notification.created_at = timezone.now() - timedelta(days=100)
        self.notification.save(update_fields=["is_read"])
        Notification.objects.filter(id=self.notification.id).update(
            created_at=timezone.now() - timedelta(days=100)
        )
        result = clean_old_notifications()
        self.assertFalse(Notification.objects.filter(id=self.notification.id).exists())
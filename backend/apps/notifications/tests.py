"""Notification model tests."""

from django.test import TestCase

from apps.notifications.models import Notification


class NotificationModelTests(TestCase):
    def test_notification_defaults_unread(self):
        n = Notification.objects.create(event_type="alert", title="Alert", message="Msg")
        self.assertFalse(n.is_read)

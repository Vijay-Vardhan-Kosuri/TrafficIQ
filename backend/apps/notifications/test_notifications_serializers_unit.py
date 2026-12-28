"""Unit tests for notifications serializer."""
from apps.notifications.views import NotificationSerializer


def test_notification_serializer_fields():
    fields = NotificationSerializer.Meta.fields
    assert "title" in fields
    assert "is_read" in fields

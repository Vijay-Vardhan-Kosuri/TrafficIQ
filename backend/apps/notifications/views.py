"""Views & serializers for Notifications."""
from django.db.models import Q
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.notifications.models import Notification
from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids, get_user_roles


class NotificationSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)

    class Meta:
        model = Notification
        fields = [
            "id",
            "recipient",
            "target_role_slug",
            "zone",
            "zone_name",
            "event_type",
            "severity",
            "title",
            "message",
            "is_read",
            "read_at",
            "metadata",
            "created_at",
        ]


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Notification.objects.select_related("zone").all()
    serializer_class = NotificationSerializer
    permission_classes = [HasPermission]
    required_permission = "notifications.view"
    filterset_fields = ["severity", "is_read", "event_type"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_superuser:
            roles = get_user_roles(user)
            qs = qs.filter(
                Q(recipient=user) | Q(target_role_slug__in=roles) | Q(target_role_slug="", recipient__isnull=True)
            )
            allowed_zones = get_user_allowed_zone_ids(user)
            if allowed_zones is not None:
                qs = qs.filter(Q(zone__isnull=True) | Q(zone_id__in=allowed_zones))
        return qs

    @action(detail=True, methods=["post"], url_path="mark-read")
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.read_at = timezone.now()
        notif.save(update_fields=["is_read", "read_at", "updated_at"])
        return Response(NotificationSerializer(notif).data)

    @action(detail=False, methods=["post"], url_path="mark-all-read")
    def mark_all_read(self, request):
        updated = self.get_queryset().filter(is_read=False).update(is_read=True, read_at=timezone.now())
        return Response({"marked_read": updated})

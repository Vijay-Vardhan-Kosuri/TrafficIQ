"""Views & serializers for System Settings."""
from rest_framework import serializers, viewsets

from apps.audit.models import record_audit_event
from apps.rbac.permissions import HasPermission
from apps.settings.models import DEFAULT_SYSTEM_SETTINGS, SystemSetting


class SystemSettingSerializer(serializers.ModelSerializer):
    updated_by_email = serializers.CharField(source="updated_by.email", read_only=True)

    class Meta:
        model = SystemSetting
        fields = ["id", "key", "value", "category", "description", "updated_by", "updated_by_email", "updated_at"]
        read_only_fields = ["updated_by"]


class SystemSettingViewSet(viewsets.ModelViewSet):
    queryset = SystemSetting.objects.all()
    serializer_class = SystemSettingSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "settings.view",
        "retrieve": "settings.view",
        "create": "settings.manage",
        "update": "settings.manage",
        "partial_update": "settings.manage",
        "destroy": "settings.manage",
    }
    filterset_fields = ["category"]

    def get_queryset(self):
        # Ensure defaults exist on first read
        for key, cfg in DEFAULT_SYSTEM_SETTINGS.items():
            SystemSetting.objects.get_or_create(
                key=key,
                defaults={
                    "category": cfg["category"],
                    "value": cfg["value"],
                    "description": cfg["description"],
                },
            )
        return super().get_queryset()

    def perform_update(self, serializer):
        obj = serializer.save(updated_by=self.request.user)
        record_audit_event(
            user=self.request.user,
            action="settings.updated",
            resource_type="SystemSetting",
            resource_id=obj.id,
            metadata={"key": obj.key, "value": obj.value},
        )

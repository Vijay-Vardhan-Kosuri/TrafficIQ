"""Immutable AuditLog model and helper logger."""

from django.conf import settings
from django.db import models

from apps.core.middleware import get_current_request_meta
from apps.core.models import TimeStampedModel


class AuditLog(TimeStampedModel):
    """System-wide immutable audit log for sensitive operations."""

    STATUS_SUCCESS = "success"
    STATUS_FAILURE = "failure"
    STATUS_DENIED = "denied"
    STATUS_CHOICES = [
        (STATUS_SUCCESS, "Success"),
        (STATUS_FAILURE, "Failure"),
        (STATUS_DENIED, "Denied"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    user_email = models.CharField(max_length=254, blank=True)
    action = models.CharField(max_length=120, db_index=True)
    resource_type = models.CharField(max_length=100, db_index=True)
    resource_id = models.CharField(max_length=100, blank=True, db_index=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_SUCCESS, db_index=True
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "tiq_audit_logs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["resource_type", "created_at"]),
            models.Index(fields=["action", "created_at"]),
        ]

    def save(self, *args, **kwargs):
        if self.pk and AuditLog.objects.filter(pk=self.pk).exists():
            raise PermissionError("Audit logs are immutable and cannot be modified.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionError("Audit logs cannot be deleted.")


def record_audit_event(
    *,
    user=None,
    action: str,
    resource_type: str,
    resource_id: str = "",
    status: str = AuditLog.STATUS_SUCCESS,
    metadata: dict | None = None,
):
    """Create an immutable audit log entry capturing request context."""
    meta = get_current_request_meta()
    return AuditLog.objects.create(
        user=user if (user and getattr(user, "is_authenticated", False)) else None,
        user_email=getattr(user, "email", "") if user else "",
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id else "",
        status=status,
        ip_address=meta.get("ip_address"),
        user_agent=meta.get("user_agent", ""),
        metadata=metadata or {},
    )

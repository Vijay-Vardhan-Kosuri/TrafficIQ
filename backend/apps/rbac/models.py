"""Role-Based Access Control models with permission inheritance and zone scoping."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Permission(TimeStampedModel):
    """Granular operational permission in TrafficIQ."""

    code = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    module = models.CharField(max_length=80, db_index=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "tiq_permissions"
        ordering = ["module", "code"]

    def __str__(self):
        return f"{self.code} ({self.name})"


class Role(TimeStampedModel):
    """Operational role with optional parent role for permission inheritance."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, db_index=True)
    description = models.TextField(blank=True)
    is_system_role = models.BooleanField(default=False)
    parent_role = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="child_roles",
    )

    class Meta:
        db_table = "tiq_roles"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_all_permission_codes(self, visited=None) -> set[str]:
        """Return effective permission codes including inherited parent permissions."""
        if visited is None:
            visited = set()
        if self.id in visited:
            return set()
        visited.add(self.id)
        codes = set(
            self.role_permissions.select_related("permission").values_list(
                "permission__code", flat=True
            )
        )
        if self.parent_role:
            codes |= self.parent_role.get_all_permission_codes(visited)
        return codes


class RolePermission(TimeStampedModel):
    """Mapping between Role and Permission."""

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(
        Permission, on_delete=models.CASCADE, related_name="permission_roles"
    )

    class Meta:
        db_table = "tiq_role_permissions"
        unique_together = ("role", "permission")


class UserRoleAssignment(TimeStampedModel):
    """Assigns a Role (and optional traffic zone scope) to a User."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="role_assignments",
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_assignments")
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_role_assignments",
    )
    # Empty list means global access across all zones (subject to role); non-empty restricts to listed zone IDs
    zone_ids = models.JSONField(default=list, blank=True)

    class Meta:
        db_table = "tiq_user_role_assignments"
        unique_together = ("user", "role")

    def __str__(self):
        return f"{self.user.username} -> {self.role.name}"

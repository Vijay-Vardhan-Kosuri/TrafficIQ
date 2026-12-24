"""DRF permission helpers and zone-scoping utilities for TrafficIQ."""

from rest_framework.permissions import BasePermission


def get_user_roles(user) -> list[str]:
    """Return list of role slugs assigned to user."""
    if not user or not user.is_authenticated:
        return []
    return list(user.role_assignments.select_related("role").values_list("role__slug", flat=True))


def get_user_permissions(user) -> set[str]:
    """Return set of all effective permission codes for user (including inherited)."""
    if not user or not user.is_authenticated:
        return set()
    if user.is_superuser:
        from apps.rbac.models import Permission

        return set(Permission.objects.values_list("code", flat=True))
    codes: set[str] = set()
    for assignment in user.role_assignments.select_related("role").all():
        codes |= assignment.role.get_all_permission_codes()
    return codes


def user_has_permission(user, permission_code: str) -> bool:
    """Check if user holds a specific granular permission."""
    if not user or not user.is_authenticated or not user.is_active or user.is_suspended:
        return False
    if user.is_superuser:
        return True
    return permission_code in get_user_permissions(user)


def get_user_allowed_zone_ids(user) -> set[str] | None:
    """
    Return set of allowed zone UUID strings for the user,
    or None if the user has unrestricted global zone access.
    """
    if not user or not user.is_authenticated:
        return set()
    if user.is_superuser:
        return None
    assignments = list(user.role_assignments.select_related("role").all())
    if not assignments:
        return set()
    allowed: set[str] = set()
    for assignment in assignments:
        if assignment.role.slug == "super_admin" or not assignment.zone_ids:
            return None
        for zid in assignment.zone_ids:
            allowed.add(str(zid))
    return allowed


class HasPermission(BasePermission):
    """DRF permission class checking `view.required_permission` or method-level map."""

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active or user.is_suspended:
            return False
        if user.is_superuser:
            return True

        perm_map = getattr(view, "permission_map", None)
        if isinstance(perm_map, dict):
            action = getattr(view, "action", None)
            required = perm_map.get(action) or perm_map.get(request.method)
            if required is None:
                required = getattr(view, "required_permission", None)
        else:
            required = getattr(view, "required_permission", None)

        if not required:
            return True

        if isinstance(required, (list, tuple, set)):
            user_perms = get_user_permissions(user)
            return any(code in user_perms for code in required)
        return user_has_permission(user, required)

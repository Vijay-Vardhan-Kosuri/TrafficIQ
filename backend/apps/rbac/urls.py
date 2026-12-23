"""URL routing for RBAC endpoints."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.rbac.views import PermissionViewSet, RoleViewSet, UserRoleAssignmentViewSet

router = DefaultRouter()
router.register("roles", RoleViewSet, basename="role")
router.register("permissions", PermissionViewSet, basename="permission")
router.register("role-assignments", UserRoleAssignmentViewSet, basename="role-assignment")

urlpatterns = [
    path("", include(router.urls)),
]

"""URL routing for Maintenance Management."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.maintenance.views import MaintenanceRequestViewSet

router = DefaultRouter()
router.register("maintenance", MaintenanceRequestViewSet, basename="maintenance")

urlpatterns = [
    path("", include(router.urls)),
]

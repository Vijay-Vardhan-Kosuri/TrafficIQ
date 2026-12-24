"""URL routing for Vehicle Detection."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.vehicle_detection.views import (
    MLModelVersionViewSet,
    VehicleDetectionViewSet,
    VehicleTrackViewSet,
)

router = DefaultRouter()
router.register("detections", VehicleDetectionViewSet, basename="vehicle-detection")
router.register("tracks", VehicleTrackViewSet, basename="vehicle-track")
router.register("models", MLModelVersionViewSet, basename="ml-model")

urlpatterns = [
    path("", include(router.urls)),
]

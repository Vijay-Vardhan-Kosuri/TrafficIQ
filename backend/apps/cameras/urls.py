"""URL routing for Cameras & Traffic Zones."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.cameras.views import CameraViewSet, RoadSegmentViewSet, TrafficZoneViewSet

router = DefaultRouter()
router.register("zones", TrafficZoneViewSet, basename="traffic-zone")
router.register("road-segments", RoadSegmentViewSet, basename="road-segment")
router.register("cameras", CameraViewSet, basename="camera")

urlpatterns = [
    path("", include(router.urls)),
]

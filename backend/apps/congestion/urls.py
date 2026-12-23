"""URL routing for Congestion Monitoring."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.congestion.views import CongestionEventViewSet

router = DefaultRouter()
router.register("traffic/congestion", CongestionEventViewSet, basename="traffic-congestion")

urlpatterns = [
    path("", include(router.urls)),
]

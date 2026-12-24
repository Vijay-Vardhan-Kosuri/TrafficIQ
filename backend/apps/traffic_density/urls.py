"""URL routing for Traffic Density."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.traffic_density.views import TrafficDensityViewSet

router = DefaultRouter()
router.register("traffic/density", TrafficDensityViewSet, basename="traffic-density")

urlpatterns = [
    path("", include(router.urls)),
]

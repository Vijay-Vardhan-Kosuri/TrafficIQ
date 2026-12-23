"""URL routing for Traffic Incidents."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.incidents.views import TrafficIncidentViewSet

router = DefaultRouter()
router.register("incidents", TrafficIncidentViewSet, basename="incident")

urlpatterns = [
    path("", include(router.urls)),
]

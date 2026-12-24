"""URL routing for Traffic Predictions."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.prediction.views import TrafficPredictionViewSet

router = DefaultRouter()
router.register("traffic/predictions", TrafficPredictionViewSet, basename="traffic-prediction")

urlpatterns = [
    path("", include(router.urls)),
]

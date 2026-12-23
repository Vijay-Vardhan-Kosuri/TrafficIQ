"""URL routing for Signal Optimization."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.signal_optimization.views import (
    SignalApprovalHistoryViewSet,
    SignalConfigurationViewSet,
    SignalRecommendationViewSet,
)

router = DefaultRouter()
router.register("signals/configurations", SignalConfigurationViewSet, basename="signal-config")
router.register("signals/recommendations", SignalRecommendationViewSet, basename="signal-recommendation")
router.register("signals/history", SignalApprovalHistoryViewSet, basename="signal-history")

urlpatterns = [
    path("", include(router.urls)),
]

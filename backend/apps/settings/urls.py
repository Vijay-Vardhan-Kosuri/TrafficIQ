"""URL routing for System Settings."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.settings.views import SystemSettingViewSet

router = DefaultRouter()
router.register("settings", SystemSettingViewSet, basename="system-setting")

urlpatterns = [
    path("", include(router.urls)),
]

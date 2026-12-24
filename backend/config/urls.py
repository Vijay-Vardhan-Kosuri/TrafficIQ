"""Root URL configuration for TrafficIQ backend."""

from apps.core.dashboard import DashboardOverviewView
from apps.core.views import HealthCheckView
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", HealthCheckView.as_view(), name="health-check"),
    path("api/dashboard/overview/", DashboardOverviewView.as_view(), name="dashboard-overview"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/", include("apps.accounts.urls")),
    path("api/", include("apps.rbac.urls")),
    path("api/", include("apps.cameras.urls")),
    path("api/", include("apps.video_processing.urls")),
    path("api/", include("apps.vehicle_detection.urls")),
    path("api/", include("apps.traffic_density.urls")),
    path("api/", include("apps.congestion.urls")),
    path("api/", include("apps.prediction.urls")),
    path("api/", include("apps.signal_optimization.urls")),
    path("api/", include("apps.incidents.urls")),
    path("api/", include("apps.notifications.urls")),
    path("api/", include("apps.maintenance.urls")),
    path("api/", include("apps.reports.urls")),
    path("api/", include("apps.audit.urls")),
    path("api/", include("apps.settings.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

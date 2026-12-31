"""Root URL configuration with API v1 versioning and OpenAPI schema."""

from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

api_v1_patterns = [
    path("auth/", include("apps.accounts.urls")),
    path("rbac/", include("apps.authorization.urls")),
    path("factories/", include("apps.factories.urls")),
    path("machines/", include("apps.machines.urls")),
    path("production/", include("apps.production.urls")),
    path("sensors/", include("apps.sensors.urls")),
    path("predictive/", include("apps.predictive_analytics.urls")),
    path("costs/", include("apps.cost_analysis.urls")),
    path("quality/", include("apps.quality.urls")),
    path("downtime/", include("apps.downtime.urls")),
    path("maintenance/", include("apps.maintenance.urls")),
    path("reports/", include("apps.reporting.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("health/", include("apps.core.urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include(api_v1_patterns)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]

# [PR-002] Configure API v1 root routing and OpenAPI schema

"""URL routes for sensors."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MachineSensorViewSet, SensorIngestView, SensorReadingViewSet

router = DefaultRouter()
router.register("devices", MachineSensorViewSet, basename="sensor-devices")
router.register("readings", SensorReadingViewSet, basename="sensor-readings")

urlpatterns = [
    path("ingest/", SensorIngestView.as_view(), name="sensor-ingest"),
    path("", include(router.urls)),
]

"""URL routes for production monitoring."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ProductionMonitoringSummaryView,
    ProductionOrderViewSet,
    ProductionRecordViewSet,
    ProductionTargetViewSet,
)

router = DefaultRouter()
router.register("orders", ProductionOrderViewSet, basename="production-orders")
router.register("targets", ProductionTargetViewSet, basename="production-targets")
router.register("records", ProductionRecordViewSet, basename="production-records")

urlpatterns = [
    path("summary/", ProductionMonitoringSummaryView.as_view(), name="production-summary"),
    path("", include(router.urls)),
]

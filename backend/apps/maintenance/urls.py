"""URL routes for maintenance."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FailureRecordViewSet,
    MaintenanceRecordViewSet,
    MaintenanceRequestViewSet,
    MaintenanceWorkOrderViewSet,
)

router = DefaultRouter()
router.register("requests", MaintenanceRequestViewSet, basename="maintenance-requests")
router.register("work-orders", MaintenanceWorkOrderViewSet, basename="maintenance-work-orders")
router.register("records", MaintenanceRecordViewSet, basename="maintenance-records")
router.register("failures", FailureRecordViewSet, basename="maintenance-failures")

urlpatterns = [path("", include(router.urls))]

# [PR-073] Register maintenance requests, work orders, and failure routes

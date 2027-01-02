"""URL routes for cost analysis."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CostSummaryView, EnergyConsumptionViewSet, ProductionCostViewSet

router = DefaultRouter()
router.register("records", ProductionCostViewSet, basename="production-costs")
router.register("energy", EnergyConsumptionViewSet, basename="energy-consumption")

urlpatterns = [
    path("summary/", CostSummaryView.as_view(), name="cost-summary"),
    path("", include(router.urls)),
]

# [PR-093] Register cost analysis and energy routes

"""URL routes for predictive maintenance."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    MLModelVersionViewSet,
    PredictiveResultViewSet,
    PredictMachineView,
    TrainModelView,
)

router = DefaultRouter()
router.register("models", MLModelVersionViewSet, basename="ml-models")
router.register("results", PredictiveResultViewSet, basename="predictive-results")

urlpatterns = [
    path("train/", TrainModelView.as_view(), name="predictive-train"),
    path("predict/", PredictMachineView.as_view(), name="predictive-run"),
    path("", include(router.urls)),
]

# [PR-066] Register predictive maintenance API routes

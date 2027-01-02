"""URL routes for quality control."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DefectRecordViewSet, ProductInspectionViewSet, ProductViewSet, QualitySummaryView

router = DefaultRouter()
router.register("products", ProductViewSet, basename="quality-products")
router.register("inspections", ProductInspectionViewSet, basename="quality-inspections")
router.register("defects", DefectRecordViewSet, basename="quality-defects")

urlpatterns = [
    path("summary/", QualitySummaryView.as_view(), name="quality-summary"),
    path("", include(router.urls)),
]

# [PR-082] Register quality control API routes

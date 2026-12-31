"""URL routes for factories."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DepartmentViewSet,
    FactoryViewSet,
    OperatorViewSet,
    ProductionLineViewSet,
    ShiftViewSet,
)

router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="departments")
router.register("lines", ProductionLineViewSet, basename="production-lines")
router.register("shifts", ShiftViewSet, basename="shifts")
router.register("operators", OperatorViewSet, basename="operators")
router.register("", FactoryViewSet, basename="factories")

urlpatterns = [
    path("", include(router.urls)),
]

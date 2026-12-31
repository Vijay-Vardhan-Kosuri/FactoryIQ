"""URL routes for machines."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MachineViewSet

router = DefaultRouter()
router.register("", MachineViewSet, basename="machines")

urlpatterns = [
    path("", include(router.urls)),
]

# [PR-044] Register machine analytics and status routes

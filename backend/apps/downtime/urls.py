"""URL routes for downtime."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DowntimePredictionViewSet,
    DowntimeRecordViewSet,
    DowntimeSummaryView,
    RunDowntimePredictionView,
)

router = DefaultRouter()
router.register("records", DowntimeRecordViewSet, basename="downtime-records")
router.register("predictions", DowntimePredictionViewSet, basename="downtime-predictions")

urlpatterns = [
    path("summary/", DowntimeSummaryView.as_view(), name="downtime-summary"),
    path("predict/", RunDowntimePredictionView.as_view(), name="downtime-predict"),
    path("", include(router.urls)),
]

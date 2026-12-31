"""URL routes for reporting and executive dashboard."""

from django.urls import path

from .views import ExecutiveDashboardView, ReportExportView, ReportPreviewView

urlpatterns = [
    path("dashboard/", ExecutiveDashboardView.as_view(), name="executive-dashboard"),
    path("preview/", ReportPreviewView.as_view(), name="report-preview"),
    path("export/", ReportExportView.as_view(), name="report-export"),
]

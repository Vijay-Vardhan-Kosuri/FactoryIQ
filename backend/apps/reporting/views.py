"""Views and URLs for executive dashboard and BI report exports."""

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.permissions import HasRBACPermission, get_accessible_factory_ids

from .services import ExecutiveDashboardService, ReportExportService


class ExecutiveDashboardView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "dashboard.view"

    def get(self, request):
        period = request.query_params.get("period", "monthly")
        factory_id = request.query_params.get("factory")
        line_id = request.query_params.get("line")
        factory_ids = get_accessible_factory_ids(request.user)
        data = ExecutiveDashboardService.get_dashboard_data(
            factory_ids=factory_ids, period=period, factory_id=factory_id, line_id=line_id
        )
        return Response(data)


class ReportPreviewView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "reports.view"

    def get(self, request):
        report_type = request.query_params.get("type", "production_performance")
        factory_id = request.query_params.get("factory")
        factory_ids = get_accessible_factory_ids(request.user)
        headers, rows = ReportExportService.build_dataset(
            report_type=report_type, factory_ids=factory_ids, factory_id=factory_id
        )
        return Response(
            {
                "report_type": report_type,
                "title": ReportExportService.REPORT_TYPES.get(report_type, report_type),
                "headers": headers,
                "rows": rows,
                "total_rows": len(rows),
            }
        )


class ReportExportView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "reports.view"

    def get(self, request):
        report_type = request.query_params.get("type", "production_performance")
        fmt = request.query_params.get("export_format", "csv").lower()
        factory_id = request.query_params.get("factory")
        factory_ids = get_accessible_factory_ids(request.user)
        headers, rows = ReportExportService.build_dataset(
            report_type=report_type, factory_ids=factory_ids, factory_id=factory_id
        )
        if fmt in ("xlsx", "excel"):
            return ReportExportService.export_excel(report_type, headers, rows)
        if fmt == "pdf":
            return ReportExportService.export_pdf(report_type, headers, rows)
        return ReportExportService.export_csv(report_type, headers, rows)

# [PR-107] Expose executive dashboard, report preview, and export views

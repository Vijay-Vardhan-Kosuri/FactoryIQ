"""Executive Dashboard aggregation and CSV/Excel/PDF report generation service."""

import csv
import io
from datetime import timedelta

from django.db.models import Sum
from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from apps.authorization.models import AuditLog
from apps.cost_analysis.models import EnergyConsumption, ProductionCost
from apps.downtime.models import DowntimeRecord
from apps.factories.models import Factory, ProductionLine
from apps.machines.models import Machine
from apps.maintenance.models import FailureRecord, MaintenanceWorkOrder
from apps.notifications.models import Notification
from apps.predictive_analytics.models import PredictiveMaintenanceResult
from apps.production.models import ProductionOrder, ProductionRecord, ProductionTarget
from apps.quality.models import ProductInspection


class ExecutiveDashboardService:
    """Computes centralized KPIs and chart series from live database records."""

    PERIOD_DAYS = {"daily": 1, "weekly": 7, "monthly": 30, "yearly": 365}

    @staticmethod
    def get_dashboard_data(
        factory_ids=None, period: str = "monthly", factory_id=None, line_id=None
    ) -> dict:
        days = ExecutiveDashboardService.PERIOD_DAYS.get(period, 30)
        since = timezone.now() - timedelta(days=days)
        since_date = since.date()

        fac_qs = Factory.objects.filter(is_active=True)
        line_qs = ProductionLine.objects.all()
        mach_qs = Machine.objects.all()
        prod_rec_qs = ProductionRecord.objects.filter(recorded_at__gte=since)
        target_qs = ProductionTarget.objects.filter(target_date__gte=since_date)
        downtime_qs = DowntimeRecord.objects.filter(start_time__gte=since)
        insp_qs = ProductInspection.objects.filter(scheduled_at__gte=since)
        cost_qs = ProductionCost.objects.filter(period_date__gte=since_date)
        maint_wo_qs = MaintenanceWorkOrder.objects.filter(created_at__gte=since)
        pred_qs = PredictiveMaintenanceResult.objects.select_related("machine").filter(
            risk_level__in=("high", "critical")
        )
        notif_qs = Notification.objects.all()

        if factory_ids is not None:
            fac_qs = fac_qs.filter(id__in=factory_ids)
            line_qs = line_qs.filter(factory_id__in=factory_ids)
            mach_qs = mach_qs.filter(factory_id__in=factory_ids)
            prod_rec_qs = prod_rec_qs.filter(factory_id__in=factory_ids)
            target_qs = target_qs.filter(factory_id__in=factory_ids)
            downtime_qs = downtime_qs.filter(factory_id__in=factory_ids)
            insp_qs = insp_qs.filter(factory_id__in=factory_ids)
            cost_qs = cost_qs.filter(factory_id__in=factory_ids)
            maint_wo_qs = maint_wo_qs.filter(factory_id__in=factory_ids)
            pred_qs = pred_qs.filter(machine__factory_id__in=factory_ids)

        if factory_id:
            fac_qs = fac_qs.filter(id=factory_id)
            line_qs = line_qs.filter(factory_id=factory_id)
            mach_qs = mach_qs.filter(factory_id=factory_id)
            prod_rec_qs = prod_rec_qs.filter(factory_id=factory_id)
            target_qs = target_qs.filter(factory_id=factory_id)
            downtime_qs = downtime_qs.filter(factory_id=factory_id)
            insp_qs = insp_qs.filter(factory_id=factory_id)
            cost_qs = cost_qs.filter(factory_id=factory_id)
            maint_wo_qs = maint_wo_qs.filter(factory_id=factory_id)
            pred_qs = pred_qs.filter(machine__factory_id=factory_id)

        if line_id:
            line_qs = line_qs.filter(id=line_id)
            mach_qs = mach_qs.filter(production_line_id=line_id)
            prod_rec_qs = prod_rec_qs.filter(production_line_id=line_id)
            target_qs = target_qs.filter(production_line_id=line_id)
            downtime_qs = downtime_qs.filter(production_line_id=line_id)
            insp_qs = insp_qs.filter(production_line_id=line_id)
            cost_qs = cost_qs.filter(production_line_id=line_id)

        total_machines = mach_qs.count()
        operational_machines = mach_qs.filter(status=Machine.STATUS_RUNNING).count()
        maintenance_machines = mach_qs.filter(status=Machine.STATUS_MAINTENANCE).count()

        today = timezone.now().date()
        prod_today = (
            ProductionRecord.objects.filter(recorded_at__date=today)
            .filter(**({"factory_id": factory_id} if factory_id else {}))
            .aggregate(total=Sum("quantity_produced"))
            .get("total")
            or 0
        )
        total_produced = prod_rec_qs.aggregate(total=Sum("quantity_produced")).get("total") or 0
        total_target = target_qs.aggregate(total=Sum("target_units")).get("total") or 0
        target_achievement = (
            round((total_produced / total_target) * 100.0, 2) if total_target > 0 else 0.0
        )

        downtime_hours = round(
            (downtime_qs.aggregate(total=Sum("duration_minutes")).get("total") or 0.0) / 60.0, 2
        )

        insp_agg = insp_qs.aggregate(
            inspected=Sum("inspected_units"), rejected=Sum("rejected_units")
        )
        inspected = insp_agg.get("inspected") or 0
        rejected = insp_agg.get("rejected") or 0
        defect_rate = round((rejected / inspected) * 100.0, 2) if inspected > 0 else 0.0

        costs = list(cost_qs)
        total_prod_cost = round(sum(c.actual_total_cost for c in costs), 2)
        total_maint_expense = round(
            sum(float(c.maintenance_cost) for c in costs)
            + float(maint_wo_qs.aggregate(total=Sum("actual_cost")).get("total") or 0.0),
            2,
        )

        utilization_pct = round((operational_machines / max(total_machines, 1)) * 100.0, 2)
        availability = max(
            0.0,
            min(
                100.0, 100.0 - (downtime_hours / max(days * max(total_machines, 1) * 8, 1)) * 100.0
            ),
        )
        quality_factor = max(0.0, 100.0 - defect_rate)
        perf_factor = min(100.0, target_achievement if target_achievement > 0 else 88.0)
        oee_pct = round(
            (availability / 100.0) * (perf_factor / 100.0) * (quality_factor / 100.0) * 100.0, 2
        )

        production_by_factory = list(
            prod_rec_qs.values("factory__name")
            .annotate(produced=Sum("quantity_produced"), defective=Sum("quantity_defective"))
            .order_by("-produced")
        )

        critical_alerts = [
            {
                "id": str(p.id),
                "machine_code": p.machine.machine_code,
                "machine_name": p.machine.name,
                "risk_level": p.risk_level,
                "failure_probability": p.failure_probability,
                "recommendation": p.recommendation_text,
                "predicted_at": p.predicted_at.isoformat(),
            }
            for p in pred_qs[:8]
        ]

        recent_activities = [
            {
                "id": str(a.id),
                "action": a.action,
                "module": a.module,
                "actor": a.actor.email if a.actor else "System",
                "created_at": a.created_at.isoformat(),
            }
            for a in AuditLog.objects.select_related("actor").all()[:10]
        ]

        return {
            "kpis": {
                "total_factories": fac_qs.count(),
                "active_production_lines": line_qs.filter(
                    status=ProductionLine.STATUS_ACTIVE
                ).count(),
                "total_machines": total_machines,
                "operational_machines": operational_machines,
                "machines_under_maintenance": maintenance_machines,
                "production_output_today": prod_today,
                "total_produced_period": total_produced,
                "target_achievement_pct": target_achievement,
                "oee_pct": oee_pct,
                "machine_utilization_pct": utilization_pct,
                "total_downtime_hours": downtime_hours,
                "defect_rate_pct": defect_rate,
                "production_cost": total_prod_cost,
                "maintenance_expenses": total_maint_expense,
                "critical_alerts_count": pred_qs.count(),
                "unread_notifications": notif_qs.filter(is_read=False).count(),
            },
            "production_by_factory": [
                {
                    "factory": r["factory__name"],
                    "produced": r["produced"] or 0,
                    "defective": r["defective"] or 0,
                }
                for r in production_by_factory
            ],
            "critical_alerts": critical_alerts,
            "recent_activities": recent_activities,
        }


class ReportExportService:
    """Generates tabular datasets and exports to CSV, Excel (.xlsx), and PDF."""

    REPORT_TYPES = {
        "production_performance": "Production Performance",
        "machine_utilization": "Machine Utilization & Telemetry",
        "equipment_failures": "Equipment Failures",
        "predictive_maintenance": "Predictive Maintenance",
        "downtime_analysis": "Downtime Analysis",
        "production_costs": "Production Costs",
        "quality_performance": "Quality Performance",
        "energy_consumption": "Energy Consumption",
        "factory_comparisons": "Factory Comparisons",
    }

    @staticmethod
    def build_dataset(
        report_type: str, factory_ids=None, factory_id=None
    ) -> tuple[list[str], list[list]]:
        def _scope(qs, field="factory_id"):
            if factory_ids is not None:
                qs = qs.filter(**{f"{field}__in": factory_ids})
            if factory_id:
                qs = qs.filter(**{field: factory_id})
            return qs

        if report_type == "production_performance":
            qs = _scope(ProductionOrder.objects.select_related("factory", "production_line"))
            headers = [
                "Order Number",
                "Product",
                "Factory",
                "Line",
                "Target Qty",
                "Produced Qty",
                "Completion %",
                "Status",
            ]
            rows = [
                [
                    o.order_number,
                    o.product_name,
                    o.factory.name,
                    o.production_line.name,
                    o.target_quantity,
                    o.produced_quantity,
                    o.completion_percentage,
                    o.status,
                ]
                for o in qs[:200]
            ]
        elif report_type == "machine_utilization":
            qs = _scope(Machine.objects.select_related("factory", "production_line"))
            headers = [
                "Machine Code",
                "Name",
                "Category",
                "Factory",
                "Status",
                "Operating Hours",
                "Temp (C)",
                "Vibration (mm/s)",
                "Energy (kWh)",
            ]
            rows = [
                [
                    m.machine_code,
                    m.name,
                    m.category,
                    m.factory.name,
                    m.status,
                    m.operating_hours,
                    m.temperature,
                    m.vibration,
                    m.energy_consumption_kwh,
                ]
                for m in qs[:200]
            ]
        elif report_type == "equipment_failures":
            qs = _scope(FailureRecord.objects.select_related("machine", "factory"))
            headers = [
                "Failure Code",
                "Machine",
                "Factory",
                "Severity",
                "Component",
                "Repair Cost",
                "Occurred At",
            ]
            rows = [
                [
                    f.failure_code,
                    f.machine.machine_code,
                    f.factory.name,
                    f.severity,
                    f.component,
                    float(f.repair_cost),
                    f.occurred_at.strftime("%Y-%m-%d %H:%M"),
                ]
                for f in qs[:200]
            ]
        elif report_type == "predictive_maintenance":
            qs = _scope(
                PredictiveMaintenanceResult.objects.select_related("machine", "machine__factory"),
                field="machine__factory_id",
            )
            headers = [
                "Machine",
                "Factory",
                "Health Score",
                "Failure Prob %",
                "Risk Level",
                "Est RUL (h)",
                "Priority",
                "Predicted At",
            ]
            rows = [
                [
                    p.machine.machine_code,
                    p.machine.factory.name,
                    p.health_score,
                    p.failure_probability,
                    p.risk_level,
                    p.estimated_rul_hours,
                    p.recommended_priority,
                    p.predicted_at.strftime("%Y-%m-%d %H:%M"),
                ]
                for p in qs[:200]
            ]
        elif report_type == "downtime_analysis":
            qs = _scope(DowntimeRecord.objects.select_related("machine", "factory"))
            headers = [
                "Machine",
                "Factory",
                "Type",
                "Root Cause",
                "Duration (min)",
                "Est Cost",
                "Start Time",
            ]
            rows = [
                [
                    d.machine.machine_code,
                    d.factory.name,
                    d.downtime_type,
                    d.root_cause_category,
                    d.duration_minutes,
                    float(d.estimated_cost),
                    d.start_time.strftime("%Y-%m-%d %H:%M"),
                ]
                for d in qs[:200]
            ]
        elif report_type == "production_costs":
            qs = _scope(ProductionCost.objects.select_related("factory"))
            headers = [
                "Date",
                "Factory",
                "Units",
                "Actual Cost",
                "Estimated Cost",
                "Cost/Unit",
                "Variance",
            ]
            rows = [
                [
                    str(c.period_date),
                    c.factory.name,
                    c.units_produced,
                    c.actual_total_cost,
                    float(c.estimated_total_cost),
                    c.cost_per_unit,
                    c.cost_variance,
                ]
                for c in qs[:200]
            ]
        elif report_type == "quality_performance":
            qs = _scope(ProductInspection.objects.select_related("product", "factory"))
            headers = [
                "Inspection Code",
                "Product",
                "Factory",
                "Inspected",
                "Accepted",
                "Rejected",
                "Defect %",
                "Approval",
            ]
            rows = [
                [
                    i.inspection_code,
                    i.product.name,
                    i.factory.name,
                    i.inspected_units,
                    i.accepted_units,
                    i.rejected_units,
                    i.defect_rate_pct,
                    i.approval_status,
                ]
                for i in qs[:200]
            ]
        elif report_type == "energy_consumption":
            qs = _scope(EnergyConsumption.objects.select_related("machine", "factory"))
            headers = [
                "Date",
                "Machine",
                "Factory",
                "kWh Consumed",
                "Peak kW",
                "Cost/kWh",
                "Total Energy Cost",
            ]
            rows = [
                [
                    str(e.recorded_date),
                    e.machine.machine_code,
                    e.factory.name,
                    e.kwh_consumed,
                    e.peak_demand_kw,
                    e.cost_per_kwh,
                    float(e.total_energy_cost),
                ]
                for e in qs[:200]
            ]
        else:
            qs = Factory.objects.all()
            if factory_ids is not None:
                qs = qs.filter(id__in=factory_ids)
            headers = ["Code", "Name", "Location", "Country", "Capacity/Day", "Lines", "Machines"]
            rows = [
                [
                    f.code,
                    f.name,
                    f.location,
                    f.country,
                    f.capacity_units_per_day,
                    f.production_lines.count(),
                    f.machines.count(),
                ]
                for f in qs
            ]

        return headers, rows

    @staticmethod
    def export_csv(report_type: str, headers: list[str], rows: list[list]) -> HttpResponse:
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{report_type}.csv"'
        writer = csv.writer(response)
        writer.writerow(headers)
        writer.writerows(rows)
        return response

    @staticmethod
    def export_excel(report_type: str, headers: list[str], rows: list[list]) -> HttpResponse:
        wb = Workbook()
        ws = wb.active
        ws.title = report_type[:31]
        ws.append(headers)
        for row in rows:
            ws.append(row)
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = f'attachment; filename="{report_type}.xlsx"'
        return response

    @staticmethod
    def export_pdf(report_type: str, headers: list[str], rows: list[list]) -> HttpResponse:
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        title = ReportExportService.REPORT_TYPES.get(
            report_type, report_type.replace("_", " ").title()
        )
        p.setFont("Helvetica-Bold", 14)
        p.drawString(40, height - 45, f"Manufacturing Analytics Report: {title}")
        p.setFont("Helvetica", 9)
        p.drawString(40, height - 62, f"Generated: {timezone.now().strftime('%Y-%m-%d %H:%M UTC')}")

        y = height - 90
        p.setFont("Helvetica-Bold", 8)
        p.drawString(40, y, " | ".join(str(h) for h in headers)[:115])
        y -= 16
        p.setFont("Helvetica", 8)
        for row in rows[:45]:
            if y < 50:
                p.showPage()
                y = height - 50
                p.setFont("Helvetica", 8)
            line = " | ".join(str(col) for col in row)[:115]
            p.drawString(40, y, line)
            y -= 13

        p.save()
        buffer.seek(0)
        response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{report_type}.pdf"'
        return response

# [PR-106] Build executive dashboard aggregation and CSV/Excel/PDF exports

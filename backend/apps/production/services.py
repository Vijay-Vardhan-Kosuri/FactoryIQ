"""Production monitoring business logic and WebSocket broadcasting."""

import logging
from datetime import timedelta

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from django.db.models import Sum
from django.db.models.functions import TruncHour
from django.utils import timezone

from apps.core.exceptions import ServiceError

from .models import ProductionOrder, ProductionRecord, ProductionTarget

logger = logging.getLogger("apps.production")


class ProductionService:
    """Service layer for production orders, records, and live monitoring."""

    @staticmethod
    @transaction.atomic
    def record_production(
        production_order: ProductionOrder,
        quantity_produced: int,
        quantity_defective: int = 0,
        wip_units: int = 0,
        shift=None,
        operator=None,
        is_simulated: bool = False,
        notes: str = "",
    ) -> ProductionRecord:
        if quantity_produced < 0 or quantity_defective < 0:
            raise ServiceError("Production quantities cannot be negative.", "invalid_quantity", 400)
        if quantity_defective > quantity_produced:
            raise ServiceError(
                "Defective quantity cannot exceed total produced quantity.",
                "invalid_defect_qty",
                400,
            )
        if production_order.status == ProductionOrder.STATUS_CANCELLED:
            raise ServiceError(
                "Cannot record output for a cancelled production order.", "order_cancelled", 400
            )

        record = ProductionRecord.objects.create(
            production_order=production_order,
            factory=production_order.factory,
            production_line=production_order.production_line,
            shift=shift,
            operator=operator or production_order.assigned_operator,
            quantity_produced=quantity_produced,
            quantity_defective=quantity_defective,
            wip_units=wip_units,
            is_simulated=is_simulated,
            notes=notes,
        )

        production_order.produced_quantity += quantity_produced
        production_order.wip_inventory = wip_units
        if production_order.status == ProductionOrder.STATUS_SCHEDULED:
            production_order.status = ProductionOrder.STATUS_IN_PROGRESS
            production_order.actual_start = timezone.now()
        if production_order.produced_quantity >= production_order.target_quantity:
            production_order.status = ProductionOrder.STATUS_COMPLETED
            production_order.actual_end = timezone.now()
        production_order.save()

        ProductionService.broadcast_production_event(
            {
                "event": "production_recorded",
                "order_id": str(production_order.id),
                "order_number": production_order.order_number,
                "factory_id": str(production_order.factory_id),
                "line_id": str(production_order.production_line_id),
                "quantity_produced": quantity_produced,
                "total_produced": production_order.produced_quantity,
                "completion_percentage": production_order.completion_percentage,
                "status": production_order.status,
                "is_simulated": is_simulated,
                "recorded_at": record.recorded_at.isoformat(),
            }
        )
        return record

    @staticmethod
    def broadcast_production_event(payload: dict) -> None:
        try:
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    "production_live",
                    {"type": "production_update", "data": payload},
                )
        except Exception as exc:
            logger.debug("WebSocket broadcast skipped: %s", exc)

    @staticmethod
    def get_monitoring_summary(factory_ids=None, factory_id=None, line_id=None) -> dict:
        orders_qs = ProductionOrder.objects.select_related("factory", "production_line")
        records_qs = ProductionRecord.objects.select_related("shift", "production_line")
        targets_qs = ProductionTarget.objects.all()

        if factory_ids is not None:
            orders_qs = orders_qs.filter(factory_id__in=factory_ids)
            records_qs = records_qs.filter(factory_id__in=factory_ids)
            targets_qs = targets_qs.filter(factory_id__in=factory_ids)

        if factory_id:
            orders_qs = orders_qs.filter(factory_id=factory_id)
            records_qs = records_qs.filter(factory_id=factory_id)
            targets_qs = targets_qs.filter(factory_id=factory_id)

        if line_id:
            orders_qs = orders_qs.filter(production_line_id=line_id)
            records_qs = records_qs.filter(production_line_id=line_id)
            targets_qs = targets_qs.filter(production_line_id=line_id)

        today = timezone.now().date()
        last_24h = timezone.now() - timedelta(hours=24)

        today_agg = records_qs.filter(recorded_at__date=today).aggregate(
            produced=Sum("quantity_produced"),
            defective=Sum("quantity_defective"),
            wip=Sum("wip_units"),
        )
        target_today = (
            targets_qs.filter(target_date=today).aggregate(total=Sum("target_units")).get("total")
            or 0
        )

        hourly = (
            records_qs.filter(recorded_at__gte=last_24h)
            .annotate(hour=TruncHour("recorded_at"))
            .values("hour")
            .annotate(produced=Sum("quantity_produced"), defective=Sum("quantity_defective"))
            .order_by("hour")
        )

        shift_wise = (
            records_qs.filter(recorded_at__gte=last_24h)
            .values("shift__name")
            .annotate(produced=Sum("quantity_produced"), defective=Sum("quantity_defective"))
        )

        produced_today = today_agg.get("produced") or 0
        target_achievement = (
            round((produced_today / target_today) * 100.0, 2) if target_today > 0 else 0.0
        )

        return {
            "produced_today": produced_today,
            "defective_today": today_agg.get("defective") or 0,
            "wip_inventory": today_agg.get("wip") or 0,
            "target_today": target_today,
            "target_achievement_pct": target_achievement,
            "active_orders": orders_qs.filter(status=ProductionOrder.STATUS_IN_PROGRESS).count(),
            "delayed_orders": orders_qs.filter(status=ProductionOrder.STATUS_DELAYED).count(),
            "bottleneck_orders": orders_qs.filter(is_bottleneck=True).count(),
            "hourly_output": [
                {
                    "hour": row["hour"].strftime("%H:%M") if row["hour"] else "",
                    "produced": row["produced"] or 0,
                    "defective": row["defective"] or 0,
                }
                for row in hourly
            ],
            "shift_wise": [
                {
                    "shift": row["shift__name"] or "Unassigned",
                    "produced": row["produced"] or 0,
                    "defective": row["defective"] or 0,
                }
                for row in shift_wise
            ],
        }

# [PR-036] Record production output, auto-complete orders, and broadcast WS

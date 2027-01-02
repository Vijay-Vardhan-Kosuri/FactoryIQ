"""Cost analysis serializers, views, and URLs."""

from datetime import timedelta

from django.db.models import Sum
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.permissions import (
    FactoryScopeMixin,
    HasRBACPermission,
    get_accessible_factory_ids,
)

from .models import EnergyConsumption, ProductionCost


class ProductionCostSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    line_name = serializers.CharField(source="production_line.name", read_only=True, default=None)
    actual_total_cost = serializers.ReadOnlyField()
    cost_per_unit = serializers.ReadOnlyField()
    cost_variance = serializers.ReadOnlyField()

    class Meta:
        model = ProductionCost
        fields = [
            "id",
            "factory",
            "factory_name",
            "production_line",
            "line_name",
            "production_order",
            "period_date",
            "raw_material_cost",
            "labor_cost",
            "electricity_cost",
            "machine_operating_cost",
            "maintenance_cost",
            "overhead_cost",
            "estimated_total_cost",
            "units_produced",
            "actual_total_cost",
            "cost_per_unit",
            "cost_variance",
            "notes",
            "created_at",
        ]


class EnergyConsumptionSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)

    class Meta:
        model = EnergyConsumption
        fields = [
            "id",
            "factory",
            "factory_name",
            "machine",
            "machine_code",
            "recorded_date",
            "kwh_consumed",
            "peak_demand_kw",
            "cost_per_kwh",
            "total_energy_cost",
        ]
        read_only_fields = ["total_energy_cost"]


class ProductionCostViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = ProductionCost.objects.select_related("factory", "production_line").all()
    serializer_class = ProductionCostSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "costs.view",
        "retrieve": "costs.view",
        "create": "costs.manage",
        "update": "costs.manage",
        "partial_update": "costs.manage",
        "destroy": "costs.manage",
    }
    filterset_fields = ["factory", "production_line", "period_date"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())


class EnergyConsumptionViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = EnergyConsumption.objects.select_related("factory", "machine").all()
    serializer_class = EnergyConsumptionSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "costs.view",
        "retrieve": "costs.view",
        "create": "costs.manage",
        "update": "costs.manage",
        "partial_update": "costs.manage",
        "destroy": "costs.manage",
    }
    filterset_fields = ["factory", "machine", "recorded_date"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())


class CostSummaryView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "costs.view"

    def get(self, request):
        days = int(request.query_params.get("days", 30))
        factory_id = request.query_params.get("factory")
        since = timezone.now().date() - timedelta(days=days)

        qs = ProductionCost.objects.select_related("factory").filter(period_date__gte=since)
        factory_ids = get_accessible_factory_ids(request.user)
        if factory_ids is not None:
            qs = qs.filter(factory_id__in=factory_ids)
        if factory_id:
            qs = qs.filter(factory_id=factory_id)

        records = list(qs)
        total_actual = round(sum(r.actual_total_cost for r in records), 2)
        total_estimated = round(sum(float(r.estimated_total_cost) for r in records), 2)
        total_units = sum(r.units_produced for r in records)
        avg_cost_per_unit = round(total_actual / total_units, 2) if total_units > 0 else 0.0

        breakdown = {
            "raw_material": round(sum(float(r.raw_material_cost) for r in records), 2),
            "labor": round(sum(float(r.labor_cost) for r in records), 2),
            "electricity": round(sum(float(r.electricity_cost) for r in records), 2),
            "machine_operating": round(sum(float(r.machine_operating_cost) for r in records), 2),
            "maintenance": round(sum(float(r.maintenance_cost) for r in records), 2),
            "overhead": round(sum(float(r.overhead_cost) for r in records), 2),
        }

        by_factory_map: dict[str, dict] = {}
        for r in records:
            fname = r.factory.name
            if fname not in by_factory_map:
                by_factory_map[fname] = {"factory": fname, "actual": 0.0, "estimated": 0.0}
            by_factory_map[fname]["actual"] = round(
                by_factory_map[fname]["actual"] + r.actual_total_cost, 2
            )
            by_factory_map[fname]["estimated"] = round(
                by_factory_map[fname]["estimated"] + float(r.estimated_total_cost), 2
            )

        energy_qs = EnergyConsumption.objects.filter(recorded_date__gte=since)
        if factory_ids is not None:
            energy_qs = energy_qs.filter(factory_id__in=factory_ids)
        if factory_id:
            energy_qs = energy_qs.filter(factory_id=factory_id)
        total_kwh = round(energy_qs.aggregate(total=Sum("kwh_consumed")).get("total") or 0.0, 2)

        return Response(
            {
                "total_actual_cost": total_actual,
                "total_estimated_cost": total_estimated,
                "cost_variance": round(total_actual - total_estimated, 2),
                "total_units_produced": total_units,
                "avg_cost_per_unit": avg_cost_per_unit,
                "total_kwh": total_kwh,
                "breakdown": breakdown,
                "by_factory": list(by_factory_map.values()),
            }
        )

# [PR-092] Expose cost records, energy consumption, and summary APIs

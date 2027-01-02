"""Downtime serializers, ML prediction service, views, and URLs."""

from datetime import timedelta

import numpy as np
from django.db.models import Count, Sum
from django.utils import timezone
from rest_framework import serializers, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.permissions import (
    FactoryScopeMixin,
    HasRBACPermission,
    get_accessible_factory_ids,
)
from apps.machines.models import Machine

from .models import DowntimePrediction, DowntimeRecord


class DowntimeRecordSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    machine_name = serializers.CharField(source="machine.name", read_only=True)
    factory_name = serializers.CharField(source="factory.name", read_only=True)

    class Meta:
        model = DowntimeRecord
        fields = [
            "id",
            "factory",
            "factory_name",
            "production_line",
            "machine",
            "machine_code",
            "machine_name",
            "downtime_type",
            "root_cause_category",
            "start_time",
            "end_time",
            "duration_minutes",
            "estimated_cost",
            "root_cause_notes",
            "corrective_action",
            "reported_by",
            "created_at",
        ]


class DowntimePredictionSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    machine_name = serializers.CharField(source="machine.name", read_only=True)
    factory_name = serializers.CharField(source="machine.factory.name", read_only=True)

    class Meta:
        model = DowntimePrediction
        fields = [
            "id",
            "machine",
            "machine_code",
            "machine_name",
            "factory_name",
            "downtime_probability",
            "risk_level",
            "estimated_downtime_cost",
            "primary_risk_factor",
            "recommended_action",
            "is_simulated_data",
            "predicted_at",
        ]


class DowntimeMLService:
    """Computes downtime risk probability using machine telemetry and historical incidents."""

    @staticmethod
    def predict_for_machine(machine: Machine) -> DowntimePrediction:
        since = timezone.now() - timedelta(days=30)
        recent_incidents = DowntimeRecord.objects.filter(
            machine=machine, start_time__gte=since
        ).count()
        logit = (
            -1.4
            + 0.03 * max(machine.temperature - 60.0, 0.0)
            + 0.42 * max(machine.vibration - 2.4, 0.0)
            + 0.25 * recent_incidents
            + (
                1.2
                if machine.status in (Machine.STATUS_BREAKDOWN, Machine.STATUS_MAINTENANCE)
                else 0.0
            )
        )
        prob_pct = round(float(1.0 / (1.0 + np.exp(-logit))) * 100.0, 2)

        if prob_pct >= 75:
            risk = "critical"
            action_text = (
                "Schedule immediate maintenance intervention and prepare standby line capacity."
            )
        elif prob_pct >= 50:
            risk = "high"
            action_text = "Inspect mechanical/thermal subsystems within 24 hours to avert unplanned stoppages."
        elif prob_pct >= 25:
            risk = "medium"
            action_text = "Increase sensor polling frequency and review spare part readiness."
        else:
            risk = "low"
            action_text = "Low downtime risk; maintain standard preventive schedule."

        factor = (
            "Vibration & Incident Frequency"
            if machine.vibration > 2.5
            else "Thermal & Operating Load"
        )
        est_cost = round((prob_pct / 100.0) * machine.rated_capacity_per_hour * 45.0, 2)

        return DowntimePrediction.objects.create(
            machine=machine,
            downtime_probability=prob_pct,
            risk_level=risk,
            estimated_downtime_cost=est_cost,
            primary_risk_factor=factor,
            recommended_action=action_text,
            is_simulated_data=True,
        )


class DowntimeRecordViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = DowntimeRecord.objects.select_related("factory", "machine", "production_line").all()
    serializer_class = DowntimeRecordSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "downtime.view",
        "retrieve": "downtime.view",
        "create": "downtime.manage",
        "update": "downtime.manage",
        "partial_update": "downtime.manage",
        "destroy": "downtime.manage",
    }
    filterset_fields = ["factory", "machine", "downtime_type", "root_cause_category"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)


class DowntimePredictionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DowntimePrediction.objects.select_related("machine", "machine__factory").all()
    serializer_class = DowntimePredictionSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "downtime.view"
    filterset_fields = ["machine", "risk_level"]

    def get_queryset(self):
        qs = super().get_queryset()
        factory_ids = get_accessible_factory_ids(self.request.user)
        if factory_ids is None:
            return qs
        return qs.filter(machine__factory_id__in=factory_ids)


class RunDowntimePredictionView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "downtime.manage"

    def post(self, request):
        machine_id = request.data.get("machine_id")
        if machine_id:
            machine = Machine.objects.get(pk=machine_id)
            pred = DowntimeMLService.predict_for_machine(machine)
            return Response(DowntimePredictionSerializer(pred).data, status=status.HTTP_201_CREATED)

        qs = Machine.objects.all()
        factory_ids = get_accessible_factory_ids(request.user)
        if factory_ids is not None:
            qs = qs.filter(factory_id__in=factory_ids)
        preds = [DowntimeMLService.predict_for_machine(m) for m in qs[:30]]
        return Response(
            DowntimePredictionSerializer(preds, many=True).data, status=status.HTTP_201_CREATED
        )


class DowntimeSummaryView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "downtime.view"

    def get(self, request):
        qs = DowntimeRecord.objects.all()
        factory_ids = get_accessible_factory_ids(request.user)
        if factory_ids is not None:
            qs = qs.filter(factory_id__in=factory_ids)
        factory_id = request.query_params.get("factory")
        if factory_id:
            qs = qs.filter(factory_id=factory_id)

        agg = qs.aggregate(
            total_minutes=Sum("duration_minutes"),
            total_cost=Sum("estimated_cost"),
            incident_count=Count("id"),
        )
        by_cause = list(
            qs.values("root_cause_category").annotate(
                minutes=Sum("duration_minutes"), count=Count("id")
            )
        )
        by_type = list(
            qs.values("downtime_type").annotate(minutes=Sum("duration_minutes"), count=Count("id"))
        )
        return Response(
            {
                "total_downtime_hours": round((agg.get("total_minutes") or 0.0) / 60.0, 2),
                "total_estimated_cost": float(agg.get("total_cost") or 0.0),
                "incident_count": agg.get("incident_count") or 0,
                "by_root_cause": by_cause,
                "by_type": by_type,
            }
        )

# [PR-077] Expose downtime CRUD, summary, and ML prediction endpoints

"""Maintenance serializers, views, and URLs."""

from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import FactoryScopeMixin, HasRBACPermission
from apps.machines.models import Machine

from .models import FailureRecord, MaintenanceRecord, MaintenanceRequest, MaintenanceWorkOrder


class MaintenanceRequestSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    requested_by_email = serializers.CharField(
        source="requested_by.email", read_only=True, default=None
    )

    class Meta:
        model = MaintenanceRequest
        fields = [
            "id",
            "request_code",
            "factory",
            "factory_name",
            "machine",
            "machine_code",
            "requested_by",
            "requested_by_email",
            "title",
            "description",
            "priority",
            "status",
            "is_preventive",
            "created_at",
        ]


class MaintenanceWorkOrderSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    machine_name = serializers.CharField(source="machine.name", read_only=True)
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    assigned_to_email = serializers.CharField(
        source="assigned_to.email", read_only=True, default=None
    )

    class Meta:
        model = MaintenanceWorkOrder
        fields = [
            "id",
            "work_order_number",
            "factory",
            "factory_name",
            "machine",
            "machine_code",
            "machine_name",
            "request",
            "assigned_to",
            "assigned_to_email",
            "title",
            "description",
            "maintenance_type",
            "priority",
            "status",
            "scheduled_date",
            "completed_at",
            "spare_parts_used",
            "estimated_cost",
            "actual_cost",
            "completion_notes",
            "created_at",
        ]


class MaintenanceRecordSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    factory_name = serializers.CharField(source="factory.name", read_only=True)

    class Meta:
        model = MaintenanceRecord
        fields = [
            "id",
            "work_order",
            "machine",
            "machine_code",
            "factory",
            "factory_name",
            "technician",
            "maintenance_type",
            "performed_at",
            "duration_hours",
            "cost",
            "summary",
            "spare_parts",
        ]


class FailureRecordSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    factory_name = serializers.CharField(source="factory.name", read_only=True)

    class Meta:
        model = FailureRecord
        fields = [
            "id",
            "machine",
            "machine_code",
            "factory",
            "factory_name",
            "failure_code",
            "severity",
            "occurred_at",
            "resolved_at",
            "component",
            "root_cause",
            "repair_cost",
        ]


class MaintenanceRequestViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = MaintenanceRequest.objects.select_related("factory", "machine", "requested_by").all()
    serializer_class = MaintenanceRequestSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "maintenance.view",
        "retrieve": "maintenance.view",
        "create": "maintenance.view",  # operators and engineers can submit requests
        "update": "maintenance.manage",
        "partial_update": "maintenance.manage",
        "destroy": "maintenance.manage",
    }
    filterset_fields = ["factory", "machine", "priority", "status"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)


class MaintenanceWorkOrderViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = MaintenanceWorkOrder.objects.select_related(
        "factory", "machine", "assigned_to"
    ).all()
    serializer_class = MaintenanceWorkOrderSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "maintenance.view",
        "retrieve": "maintenance.view",
        "create": "maintenance.manage",
        "update": "maintenance.manage",
        "partial_update": "maintenance.manage",
        "destroy": "maintenance.manage",
        "complete": "maintenance.manage",
    }
    filterset_fields = ["factory", "machine", "priority", "status", "maintenance_type"]
    search_fields = ["work_order_number", "title", "machine__machine_code"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        wo = self.get_object()
        wo.status = MaintenanceWorkOrder.STATUS_COMPLETED
        wo.completed_at = timezone.now()
        wo.completion_notes = request.data.get("completion_notes", wo.completion_notes)
        if "actual_cost" in request.data:
            wo.actual_cost = request.data["actual_cost"]
        wo.save()

        MaintenanceRecord.objects.create(
            work_order=wo,
            machine=wo.machine,
            factory=wo.factory,
            technician=request.user,
            maintenance_type=wo.maintenance_type,
            duration_hours=float(request.data.get("duration_hours", 2.0)),
            cost=wo.actual_cost,
            summary=wo.completion_notes or f"Completed work order {wo.work_order_number}",
            spare_parts=wo.spare_parts_used,
        )
        wo.machine.last_maintenance_date = timezone.now().date()
        if wo.machine.status == Machine.STATUS_MAINTENANCE:
            wo.machine.status = Machine.STATUS_RUNNING
        wo.machine.save(update_fields=["last_maintenance_date", "status", "updated_at"])
        return Response(MaintenanceWorkOrderSerializer(wo).data)


class MaintenanceRecordViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = MaintenanceRecord.objects.select_related("machine", "factory", "technician").all()
    serializer_class = MaintenanceRecordSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "maintenance.view",
        "retrieve": "maintenance.view",
        "create": "maintenance.manage",
    }
    filterset_fields = ["factory", "machine", "maintenance_type"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())


class FailureRecordViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = FailureRecord.objects.select_related("machine", "factory").all()
    serializer_class = FailureRecordSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "maintenance.view",
        "retrieve": "maintenance.view",
        "create": "maintenance.manage",
    }
    filterset_fields = ["factory", "machine", "severity"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

# [PR-072] Expose maintenance work order lifecycle and completion endpoints

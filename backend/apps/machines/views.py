"""Views for machines and machine performance analytics."""

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import FactoryScopeMixin, HasRBACPermission
from apps.authorization.services import AuditService

from .models import Machine
from .serializers import MachineSerializer
from .services import MachineAnalyticsService


class MachineViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = Machine.objects.select_related("factory", "production_line").all()
    serializer_class = MachineSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "machines.view",
        "retrieve": "machines.view",
        "analytics": "machines.view",
        "oee": "machines.view",
        "create": "machines.manage",
        "update": "machines.manage",
        "partial_update": "machines.manage",
        "destroy": "machines.manage",
        "update_status": "machines.manage",
    }
    filterset_fields = ["factory", "production_line", "category", "status"]
    search_fields = ["machine_code", "name", "manufacturer", "serial_number"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

    def perform_create(self, serializer):
        obj = serializer.save()
        AuditService.log(
            self.request.user,
            "machine_created",
            "machines",
            "Machine",
            str(obj.id),
            {"code": obj.machine_code},
        )

    def perform_destroy(self, instance):
        instance.soft_delete()
        AuditService.log(
            self.request.user, "machine_deleted", "machines", "Machine", str(instance.id)
        )

    @action(detail=True, methods=["get"])
    def oee(self, request, pk=None):
        machine = self.get_object()
        days = int(request.query_params.get("days", 30))
        return Response(MachineAnalyticsService.calculate_oee(machine, days=days))

    @action(detail=False, methods=["get"])
    def analytics(self, request):
        days = int(request.query_params.get("days", 30))
        qs = self.filter_queryset(self.get_queryset())
        return Response(MachineAnalyticsService.get_fleet_comparison(qs, days=days))

    @action(detail=True, methods=["post"], url_path="update-status")
    def update_status(self, request, pk=None):
        machine = self.get_object()
        new_status = request.data.get("status")
        valid_statuses = {c[0] for c in Machine.STATUS_CHOICES}
        if new_status not in valid_statuses:
            return Response(
                {"error": {"code": "invalid_status", "message": "Invalid machine status."}},
                status=400,
            )
        old_status = machine.status
        machine.status = new_status
        machine.save(update_fields=["status", "updated_at"])
        AuditService.log(
            request.user,
            "machine_status_changed",
            "machines",
            "Machine",
            str(machine.id),
            {"from": old_status, "to": new_status},
        )
        return Response(MachineSerializer(machine).data)

# [PR-043] Expose machine CRUD, status transitions, and OEE endpoints

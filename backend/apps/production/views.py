"""Views for production orders, targets, records, and live monitoring."""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.permissions import (
    FactoryScopeMixin,
    HasRBACPermission,
    get_accessible_factory_ids,
)
from apps.authorization.services import AuditService

from .models import ProductionOrder, ProductionRecord, ProductionTarget
from .serializers import (
    ProductionOrderSerializer,
    ProductionRecordSerializer,
    ProductionTargetSerializer,
)
from .services import ProductionService


class ProductionOrderViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = ProductionOrder.objects.select_related(
        "factory", "production_line", "assigned_operator"
    ).all()
    serializer_class = ProductionOrderSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "production.view",
        "retrieve": "production.view",
        "create": "production.manage",
        "update": "production.manage",
        "partial_update": "production.manage",
        "destroy": "production.manage",
        "update_status": "production.manage",
    }
    filterset_fields = ["factory", "production_line", "status", "priority", "is_bottleneck"]
    search_fields = ["order_number", "product_name", "product_sku"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

    def perform_create(self, serializer):
        obj = serializer.save(created_by=self.request.user)
        AuditService.log(
            self.request.user,
            "production_order_created",
            "production",
            "ProductionOrder",
            str(obj.id),
        )

    @action(detail=True, methods=["post"], url_path="update-status")
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get("status")
        if new_status not in {c[0] for c in ProductionOrder.STATUS_CHOICES}:
            return Response(
                {"error": {"code": "invalid_status", "message": "Invalid order status."}},
                status=400,
            )
        order.status = new_status
        order.save(update_fields=["status", "updated_at"])
        ProductionService.broadcast_production_event(
            {
                "event": "order_status_changed",
                "order_id": str(order.id),
                "order_number": order.order_number,
                "status": new_status,
            }
        )
        return Response(ProductionOrderSerializer(order).data)


class ProductionTargetViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = ProductionTarget.objects.select_related("factory", "production_line", "shift").all()
    serializer_class = ProductionTargetSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "production.view",
        "retrieve": "production.view",
        "create": "production.manage",
        "update": "production.manage",
        "partial_update": "production.manage",
        "destroy": "production.manage",
    }
    filterset_fields = ["factory", "production_line", "target_date", "shift"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())


class ProductionRecordViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = ProductionRecord.objects.select_related(
        "production_order", "factory", "production_line", "shift", "operator"
    ).all()
    serializer_class = ProductionRecordSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "production.view",
        "retrieve": "production.view",
        "create": "production.record",
    }
    filterset_fields = ["factory", "production_line", "production_order", "is_simulated"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        record = ProductionService.record_production(
            production_order=data["production_order"],
            quantity_produced=data["quantity_produced"],
            quantity_defective=data.get("quantity_defective", 0),
            wip_units=data.get("wip_units", 0),
            shift=data.get("shift"),
            operator=data.get("operator"),
            is_simulated=data.get("is_simulated", False),
            notes=data.get("notes", ""),
        )
        return Response(ProductionRecordSerializer(record).data, status=status.HTTP_201_CREATED)


class ProductionMonitoringSummaryView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "production.view"

    def get(self, request):
        factory_ids = get_accessible_factory_ids(request.user)
        factory_id = request.query_params.get("factory")
        line_id = request.query_params.get("line")
        data = ProductionService.get_monitoring_summary(
            factory_ids=factory_ids, factory_id=factory_id, line_id=line_id
        )
        return Response(data)

# [PR-035] Provide order, target, output recording, and summary endpoints

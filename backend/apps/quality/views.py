"""Quality control serializers, views, and URLs."""

from django.db.models import Sum
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.permissions import (
    FactoryScopeMixin,
    HasRBACPermission,
    get_accessible_factory_ids,
)
from apps.core.exceptions import ServiceError

from .models import DefectRecord, Product, ProductInspection, QualityReport


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "sku",
            "name",
            "category",
            "unit_price",
            "target_defect_rate_pct",
            "created_at",
        ]


class DefectRecordSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    factory_name = serializers.CharField(source="factory.name", read_only=True)

    class Meta:
        model = DefectRecord
        fields = [
            "id",
            "inspection",
            "factory",
            "factory_name",
            "product",
            "product_name",
            "category",
            "severity",
            "quantity",
            "description",
            "root_cause",
            "corrective_action",
            "created_at",
        ]


class ProductInspectionSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    line_name = serializers.CharField(source="production_line.name", read_only=True, default=None)
    inspector_email = serializers.CharField(source="inspector.email", read_only=True, default=None)
    defect_rate_pct = serializers.ReadOnlyField()
    first_pass_yield_pct = serializers.ReadOnlyField()

    class Meta:
        model = ProductInspection
        fields = [
            "id",
            "inspection_code",
            "product",
            "product_name",
            "production_order",
            "factory",
            "factory_name",
            "production_line",
            "line_name",
            "inspector",
            "inspector_email",
            "inspected_units",
            "accepted_units",
            "rejected_units",
            "rework_units",
            "defect_rate_pct",
            "first_pass_yield_pct",
            "approval_status",
            "scheduled_at",
            "completed_at",
            "notes",
            "created_at",
        ]

    def validate(self, attrs):
        inspected = attrs.get("inspected_units", getattr(self.instance, "inspected_units", 0))
        accepted = attrs.get("accepted_units", getattr(self.instance, "accepted_units", 0))
        rejected = attrs.get("rejected_units", getattr(self.instance, "rejected_units", 0))
        if accepted + rejected > inspected:
            raise serializers.ValidationError(
                "Accepted + rejected units cannot exceed inspected units."
            )
        return attrs


class QualityReportSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(
        source="factory.name", read_only=True, default="All Factories"
    )

    class Meta:
        model = QualityReport
        fields = [
            "id",
            "title",
            "factory",
            "factory_name",
            "report_date",
            "total_inspected",
            "total_accepted",
            "total_rejected",
            "defect_rate_pct",
            "first_pass_yield_pct",
            "summary",
            "created_at",
        ]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "quality.view",
        "retrieve": "quality.view",
        "create": "quality.manage",
        "update": "quality.manage",
        "partial_update": "quality.manage",
        "destroy": "quality.manage",
    }
    search_fields = ["sku", "name", "category"]


class ProductInspectionViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = ProductInspection.objects.select_related(
        "product", "factory", "production_line", "inspector"
    ).all()
    serializer_class = ProductInspectionSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "quality.view",
        "retrieve": "quality.view",
        "create": "quality.manage",
        "update": "quality.manage",
        "partial_update": "quality.manage",
        "destroy": "quality.manage",
        "approve": "quality.manage",
    }
    filterset_fields = ["factory", "product", "approval_status"]
    search_fields = ["inspection_code", "product__name", "product__sku"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

    def perform_create(self, serializer):
        serializer.save(inspector=self.request.user)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        inspection = self.get_object()
        decision = request.data.get("approval_status", "approved")
        if decision not in ("approved", "rejected", "pending"):
            raise ServiceError("Invalid approval status.", "invalid_approval", 400)
        inspection.approval_status = decision
        inspection.completed_at = timezone.now()
        inspection.save(update_fields=["approval_status", "completed_at", "updated_at"])
        return Response(ProductInspectionSerializer(inspection).data)


class DefectRecordViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = DefectRecord.objects.select_related("inspection", "factory", "product").all()
    serializer_class = DefectRecordSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "quality.view",
        "retrieve": "quality.view",
        "create": "quality.manage",
        "update": "quality.manage",
        "partial_update": "quality.manage",
        "destroy": "quality.manage",
    }
    filterset_fields = ["factory", "product", "category", "severity"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())


class QualitySummaryView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "quality.view"

    def get(self, request):
        factory_id = request.query_params.get("factory")
        insp_qs = ProductInspection.objects.select_related("factory", "product").all()
        def_qs = DefectRecord.objects.select_related("factory", "product").all()

        factory_ids = get_accessible_factory_ids(request.user)
        if factory_ids is not None:
            insp_qs = insp_qs.filter(factory_id__in=factory_ids)
            def_qs = def_qs.filter(factory_id__in=factory_ids)
        if factory_id:
            insp_qs = insp_qs.filter(factory_id=factory_id)
            def_qs = def_qs.filter(factory_id=factory_id)

        agg = insp_qs.aggregate(
            inspected=Sum("inspected_units"),
            accepted=Sum("accepted_units"),
            rejected=Sum("rejected_units"),
            rework=Sum("rework_units"),
        )
        inspected = agg.get("inspected") or 0
        accepted = agg.get("accepted") or 0
        rejected = agg.get("rejected") or 0
        rework = agg.get("rework") or 0

        defect_pct = round((rejected / inspected) * 100.0, 2) if inspected > 0 else 0.0
        fpy_pct = (
            round((max(accepted - rework, 0) / inspected) * 100.0, 2) if inspected > 0 else 0.0
        )

        by_category = list(
            def_qs.values("category").annotate(count=Sum("quantity")).order_by("-count")
        )
        by_factory = list(
            insp_qs.values("factory__name").annotate(
                inspected=Sum("inspected_units"), rejected=Sum("rejected_units")
            )
        )

        return Response(
            {
                "total_inspected": inspected,
                "total_accepted": accepted,
                "total_rejected": rejected,
                "total_rework": rework,
                "defect_rate_pct": defect_pct,
                "first_pass_yield_pct": fpy_pct,
                "defect_distribution": by_category,
                "by_factory": [
                    {
                        "factory": row["factory__name"],
                        "inspected": row["inspected"] or 0,
                        "rejected": row["rejected"] or 0,
                        "defect_rate_pct": round(
                            ((row["rejected"] or 0) / max(row["inspected"] or 1, 1)) * 100.0, 2
                        ),
                    }
                    for row in by_factory
                ],
            }
        )

# [PR-081] Expose product, inspection, defect, and approval endpoints

"""Serializers for production orders, targets, and records."""

from rest_framework import serializers

from .models import ProductionOrder, ProductionRecord, ProductionTarget


class ProductionOrderSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    line_name = serializers.CharField(source="production_line.name", read_only=True)
    operator_name = serializers.CharField(
        source="assigned_operator.full_name", read_only=True, default=None
    )
    completion_percentage = serializers.ReadOnlyField()

    class Meta:
        model = ProductionOrder
        fields = [
            "id",
            "order_number",
            "product_name",
            "product_sku",
            "factory",
            "factory_name",
            "production_line",
            "line_name",
            "target_quantity",
            "produced_quantity",
            "wip_inventory",
            "completion_percentage",
            "status",
            "priority",
            "scheduled_start",
            "scheduled_end",
            "actual_start",
            "actual_end",
            "assigned_operator",
            "operator_name",
            "is_bottleneck",
            "notes",
            "created_at",
            "updated_at",
        ]


class ProductionTargetSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    line_name = serializers.CharField(source="production_line.name", read_only=True)
    shift_name = serializers.CharField(source="shift.name", read_only=True, default=None)

    class Meta:
        model = ProductionTarget
        fields = [
            "id",
            "factory",
            "factory_name",
            "production_line",
            "line_name",
            "target_date",
            "shift",
            "shift_name",
            "target_units",
            "notes",
            "created_at",
        ]


class ProductionRecordSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="production_order.order_number", read_only=True)
    line_name = serializers.CharField(source="production_line.name", read_only=True)
    shift_name = serializers.CharField(source="shift.name", read_only=True, default=None)
    operator_name = serializers.CharField(source="operator.full_name", read_only=True, default=None)

    class Meta:
        model = ProductionRecord
        fields = [
            "id",
            "production_order",
            "order_number",
            "factory",
            "production_line",
            "line_name",
            "shift",
            "shift_name",
            "operator",
            "operator_name",
            "quantity_produced",
            "quantity_defective",
            "wip_units",
            "recorded_at",
            "is_simulated",
            "notes",
        ]
        read_only_fields = ["factory", "production_line"]

# [PR-034] Serialize production orders, targets, and completion percentage

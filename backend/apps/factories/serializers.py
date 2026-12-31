"""Serializers for factories, departments, production lines, shifts, and operators."""

from rest_framework import serializers

from .models import Department, Factory, Operator, ProductionLine, Shift


class FactorySerializer(serializers.ModelSerializer):
    manager_email = serializers.CharField(source="manager.email", read_only=True, default=None)
    line_count = serializers.IntegerField(source="production_lines.count", read_only=True)
    machine_count = serializers.IntegerField(source="machines.count", read_only=True)

    class Meta:
        model = Factory
        fields = [
            "id",
            "code",
            "name",
            "location",
            "country",
            "timezone_name",
            "industry_type",
            "capacity_units_per_day",
            "is_active",
            "manager",
            "manager_email",
            "line_count",
            "machine_count",
            "created_at",
            "updated_at",
        ]


class DepartmentSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(source="factory.name", read_only=True)

    class Meta:
        model = Department
        fields = [
            "id",
            "factory",
            "factory_name",
            "code",
            "name",
            "description",
            "head",
            "created_at",
        ]


class ProductionLineSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)
    machine_count = serializers.IntegerField(source="machines.count", read_only=True)

    class Meta:
        model = ProductionLine
        fields = [
            "id",
            "factory",
            "factory_name",
            "department",
            "department_name",
            "code",
            "name",
            "status",
            "target_units_per_hour",
            "supervisor",
            "machine_count",
            "created_at",
            "updated_at",
        ]


class ShiftSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(source="factory.name", read_only=True)

    class Meta:
        model = Shift
        fields = [
            "id",
            "factory",
            "factory_name",
            "code",
            "name",
            "start_time",
            "end_time",
            "is_active",
        ]


class OperatorSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    line_name = serializers.CharField(source="assigned_line.name", read_only=True, default=None)
    shift_name = serializers.CharField(source="shift.name", read_only=True, default=None)

    class Meta:
        model = Operator
        fields = [
            "id",
            "user",
            "employee_code",
            "full_name",
            "factory",
            "factory_name",
            "department",
            "assigned_line",
            "line_name",
            "shift",
            "shift_name",
            "skill_level",
            "is_active",
            "created_at",
        ]

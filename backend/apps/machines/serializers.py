"""Serializers for machines."""

from rest_framework import serializers

from .models import Machine


class MachineSerializer(serializers.ModelSerializer):
    factory_name = serializers.CharField(source="factory.name", read_only=True)
    line_name = serializers.CharField(source="production_line.name", read_only=True, default=None)

    class Meta:
        model = Machine
        fields = [
            "id",
            "machine_code",
            "name",
            "category",
            "manufacturer",
            "model_number",
            "serial_number",
            "installation_date",
            "factory",
            "factory_name",
            "production_line",
            "line_name",
            "status",
            "operating_hours",
            "rated_capacity_per_hour",
            "ideal_cycle_time_sec",
            "temperature",
            "vibration",
            "pressure",
            "energy_consumption_kwh",
            "last_maintenance_date",
            "created_at",
            "updated_at",
        ]

# [PR-042] Serialize machine categories, telemetry, and factory relations

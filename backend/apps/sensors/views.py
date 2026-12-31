"""Serializers, views, and URLs for sensors and IoT ingestion."""

from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.permissions import FactoryScopeMixin, HasRBACPermission

from .models import MachineSensor, SensorReading
from .services import SensorIngestionService


class MachineSensorSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    machine_name = serializers.CharField(source="machine.name", read_only=True)
    factory_name = serializers.CharField(source="factory.name", read_only=True)

    class Meta:
        model = MachineSensor
        fields = [
            "id",
            "sensor_code",
            "name",
            "sensor_type",
            "machine",
            "machine_code",
            "machine_name",
            "factory",
            "factory_name",
            "unit",
            "min_threshold",
            "max_threshold",
            "connectivity_status",
            "mqtt_topic",
            "last_reading_at",
            "is_simulated",
            "created_at",
        ]


class SensorReadingSerializer(serializers.ModelSerializer):
    sensor_code = serializers.CharField(source="sensor.sensor_code", read_only=True)
    sensor_type = serializers.CharField(source="sensor.sensor_type", read_only=True)
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)

    class Meta:
        model = SensorReading
        fields = [
            "id",
            "sensor",
            "sensor_code",
            "sensor_type",
            "machine",
            "machine_code",
            "value",
            "unit",
            "is_anomaly",
            "is_simulated",
            "source",
            "recorded_at",
        ]


class SensorIngestInputSerializer(serializers.Serializer):
    sensor_code = serializers.CharField(max_length=60)
    value = serializers.FloatField()
    source = serializers.ChoiceField(choices=["mqtt", "rest", "simulator"], default="rest")
    is_simulated = serializers.BooleanField(default=False)


class MachineSensorViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = MachineSensor.objects.select_related("machine", "factory").all()
    serializer_class = MachineSensorSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "sensors.view",
        "retrieve": "sensors.view",
        "create": "sensors.manage",
        "update": "sensors.manage",
        "partial_update": "sensors.manage",
        "destroy": "sensors.manage",
        "simulate": "sensors.manage",
    }
    filterset_fields = ["factory", "machine", "sensor_type", "connectivity_status", "is_simulated"]
    search_fields = ["sensor_code", "name", "machine__machine_code"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

    @action(detail=False, methods=["post"])
    def simulate(self, request):
        factory_id = request.data.get("factory")
        readings = SensorIngestionService.simulate_batch(factory_id=factory_id)
        return Response(
            {
                "simulated_count": len(readings),
                "is_simulated": True,
                "readings": SensorReadingSerializer(readings[:25], many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class SensorReadingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SensorReading.objects.select_related("sensor", "machine").all()
    serializer_class = SensorReadingSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "sensors.view"
    filterset_fields = ["sensor", "machine", "is_anomaly", "is_simulated", "source"]


class SensorIngestView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "sensors.manage"

    def post(self, request):
        serializer = SensorIngestInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reading = SensorIngestionService.ingest_reading(**serializer.validated_data)
        return Response(SensorReadingSerializer(reading).data, status=status.HTTP_201_CREATED)

# [PR-052] Expose sensor device CRUD, readings, ingest, and simulator APIs

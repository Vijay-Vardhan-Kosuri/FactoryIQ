"""MachineSensor and SensorReading models."""

from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel, TimeStampedModel


class MachineSensor(SoftDeleteModel):
    """IoT sensor attached to an industrial machine."""

    TYPE_TEMPERATURE = "temperature"
    TYPE_VIBRATION = "vibration"
    TYPE_PRESSURE = "pressure"
    TYPE_SPEED = "speed"
    TYPE_ENERGY = "energy"
    TYPE_HUMIDITY = "humidity"
    TYPE_CHOICES = [
        (TYPE_TEMPERATURE, "Temperature (°C)"),
        (TYPE_VIBRATION, "Vibration (mm/s)"),
        (TYPE_PRESSURE, "Pressure (bar)"),
        (TYPE_SPEED, "Spindle/Line Speed (RPM)"),
        (TYPE_ENERGY, "Energy Meter (kWh)"),
        (TYPE_HUMIDITY, "Humidity (%RH)"),
    ]

    CONN_CHOICES = [("online", "Online"), ("offline", "Offline"), ("degraded", "Degraded")]

    sensor_code = models.CharField(max_length=60, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    sensor_type = models.CharField(max_length=30, choices=TYPE_CHOICES, db_index=True)
    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="sensors"
    )
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="sensors"
    )
    unit = models.CharField(max_length=24, default="°C")
    min_threshold = models.FloatField(default=0.0)
    max_threshold = models.FloatField(default=100.0)
    connectivity_status = models.CharField(
        max_length=20, choices=CONN_CHOICES, default="online", db_index=True
    )
    mqtt_topic = models.CharField(max_length=200, blank=True)
    last_reading_at = models.DateTimeField(null=True, blank=True)
    is_simulated = models.BooleanField(default=True)

    class Meta:
        db_table = "sensors_machine_sensors"
        ordering = ["sensor_code"]


class SensorReading(TimeStampedModel):
    """Timestamped industrial sensor telemetry reading."""

    SOURCE_CHOICES = [("mqtt", "MQTT"), ("rest", "REST API"), ("simulator", "IoT Simulator")]

    sensor = models.ForeignKey(MachineSensor, on_delete=models.CASCADE, related_name="readings")
    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="sensor_readings"
    )
    value = models.FloatField()
    unit = models.CharField(max_length=24)
    is_anomaly = models.BooleanField(default=False, db_index=True)
    is_simulated = models.BooleanField(default=False, db_index=True)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="rest")
    recorded_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "sensors_readings"
        ordering = ["-recorded_at"]
        indexes = [
            models.Index(fields=["sensor", "recorded_at"]),
            models.Index(fields=["machine", "recorded_at"]),
            models.Index(fields=["is_anomaly", "recorded_at"]),
        ]

# [PR-051] Model MachineSensor and timestamped SensorReading

"""Sensor ingestion, threshold validation, IoT simulator, and WebSocket broadcast."""

import logging
import math
import random

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from django.utils import timezone

from apps.core.exceptions import ServiceError
from apps.notifications.views import NotificationService

from .models import MachineSensor, SensorReading

logger = logging.getLogger("apps.sensors")


class SensorIngestionService:
    """Validates, stores, and broadcasts IoT sensor readings."""

    @staticmethod
    @transaction.atomic
    def ingest_reading(
        sensor_code: str,
        value: float,
        source: str = "rest",
        is_simulated: bool = False,
        recorded_at=None,
    ) -> SensorReading:
        if (
            value is None
            or isinstance(value, bool)
            or not isinstance(value, (int, float))
            or math.isnan(value)
            or math.isinf(value)
        ):
            raise ServiceError(
                "Sensor reading value must be a finite number.", "invalid_sensor_value", 400
            )

        sensor = (
            MachineSensor.objects.select_related("machine", "factory")
            .filter(sensor_code=sensor_code)
            .first()
        )
        if not sensor:
            raise ServiceError(f"Unknown sensor code '{sensor_code}'.", "sensor_not_found", 404)

        is_anomaly = value < sensor.min_threshold or value > sensor.max_threshold
        ts = recorded_at or timezone.now()

        reading = SensorReading.objects.create(
            sensor=sensor,
            machine=sensor.machine,
            value=round(float(value), 4),
            unit=sensor.unit,
            is_anomaly=is_anomaly,
            is_simulated=is_simulated,
            source=source,
            recorded_at=ts,
        )

        sensor.last_reading_at = ts
        sensor.connectivity_status = "online"
        sensor.save(update_fields=["last_reading_at", "connectivity_status", "updated_at"])

        machine = sensor.machine
        update_fields = ["updated_at"]
        if sensor.sensor_type == MachineSensor.TYPE_TEMPERATURE:
            machine.temperature = reading.value
            update_fields.append("temperature")
        elif sensor.sensor_type == MachineSensor.TYPE_VIBRATION:
            machine.vibration = reading.value
            update_fields.append("vibration")
        elif sensor.sensor_type == MachineSensor.TYPE_PRESSURE:
            machine.pressure = reading.value
            update_fields.append("pressure")
        elif sensor.sensor_type == MachineSensor.TYPE_ENERGY:
            machine.energy_consumption_kwh = round(
                machine.energy_consumption_kwh + max(reading.value, 0.0), 3
            )
            update_fields.append("energy_consumption_kwh")
        machine.save(update_fields=update_fields)

        if is_anomaly:
            NotificationService.create_alert(
                title=f"Sensor Threshold Alert: {sensor.sensor_code}",
                message=(
                    f"{sensor.name} on {machine.machine_code} recorded {reading.value} {sensor.unit} "
                    f"(allowed {sensor.min_threshold}–{sensor.max_threshold} {sensor.unit})."
                ),
                severity="critical",
                category="sensor_alert",
                factory=sensor.factory,
                metadata={
                    "sensor_code": sensor.sensor_code,
                    "machine_code": machine.machine_code,
                    "value": reading.value,
                },
            )

        SensorIngestionService.broadcast_reading(
            {
                "event": "sensor_reading",
                "sensor_id": str(sensor.id),
                "sensor_code": sensor.sensor_code,
                "sensor_type": sensor.sensor_type,
                "machine_id": str(machine.id),
                "machine_code": machine.machine_code,
                "value": reading.value,
                "unit": reading.unit,
                "is_anomaly": is_anomaly,
                "is_simulated": is_simulated,
                "source": source,
                "recorded_at": reading.recorded_at.isoformat(),
            }
        )
        return reading

    @staticmethod
    def broadcast_reading(payload: dict) -> None:
        try:
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    "sensors_live",
                    {"type": "sensor_update", "data": payload},
                )
        except Exception as exc:
            logger.debug("Sensor WebSocket broadcast skipped: %s", exc)

    @staticmethod
    def simulate_batch(factory_id=None, anomaly_rate: float = 0.08) -> list[SensorReading]:
        qs = MachineSensor.objects.select_related("machine").all()
        if factory_id:
            qs = qs.filter(factory_id=factory_id)
        readings = []
        for sensor in qs:
            mid = (sensor.min_threshold + sensor.max_threshold) / 2.0
            span = max((sensor.max_threshold - sensor.min_threshold) * 0.3, 1.0)
            if random.random() < anomaly_rate:
                val = sensor.max_threshold + random.uniform(2.0, span * 0.5)
            else:
                val = random.gauss(mid, span * 0.35)
                val = max(sensor.min_threshold * 0.9, min(val, sensor.max_threshold * 1.05))
            readings.append(
                SensorIngestionService.ingest_reading(
                    sensor_code=sensor.sensor_code,
                    value=round(val, 2),
                    source="simulator",
                    is_simulated=True,
                )
            )
        return readings

# [PR-053] Validate incoming readings, update machine telemetry, and alert

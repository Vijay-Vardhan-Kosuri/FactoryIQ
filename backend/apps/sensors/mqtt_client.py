"""Paho MQTT integration for industrial sensor ingestion."""

import json
import logging

from django.conf import settings

logger = logging.getLogger("apps.sensors.mqtt")


def publish_sensor_reading(sensor_code: str, value: float, topic_prefix: str | None = None) -> bool:
    """Publish a sensor reading to the configured MQTT broker."""
    try:
        import paho.mqtt.publish as publish

        prefix = topic_prefix or settings.MQTT_TOPIC_PREFIX
        topic = f"{prefix}/{sensor_code}"
        payload = json.dumps({"sensor_code": sensor_code, "value": value, "source": "mqtt"})
        publish.single(
            topic,
            payload=payload,
            hostname=settings.MQTT_BROKER_HOST,
            port=settings.MQTT_BROKER_PORT,
        )
        return True
    except Exception as exc:
        logger.warning("MQTT publish unavailable (%s): %s", settings.MQTT_BROKER_HOST, exc)
        return False


def handle_mqtt_message(payload_bytes: bytes) -> None:
    """Parse incoming MQTT JSON payload and persist via SensorIngestionService."""
    from .services import SensorIngestionService

    data = json.loads(payload_bytes.decode("utf-8"))
    SensorIngestionService.ingest_reading(
        sensor_code=data["sensor_code"],
        value=float(data["value"]),
        source="mqtt",
        is_simulated=bool(data.get("is_simulated", False)),
    )

# [PR-054] Implement Paho MQTT publish and message ingestion handler

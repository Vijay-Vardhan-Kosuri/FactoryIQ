"""Tests for MQTT payload handler and NaN/Inf rejection."""
import json
import math
import pytest
from apps.core.exceptions import ServiceError
from apps.sensors.mqtt_client import handle_mqtt_message
from apps.sensors.services import SensorIngestionService


@pytest.mark.django_db
def test_mqtt_message_handler_ingests_reading(sensor_temp):
    payload = json.dumps({"sensor_code": sensor_temp.sensor_code, "value": 48.2}).encode("utf-8")
    handle_mqtt_message(payload)
    assert sensor_temp.readings.count() == 1
    assert sensor_temp.readings.first().source == "mqtt"


@pytest.mark.django_db
def test_sensor_ingestion_rejects_nan_and_inf(sensor_temp):
    with pytest.raises(ServiceError):
        SensorIngestionService.ingest_reading(sensor_temp.sensor_code, float("nan"))
    with pytest.raises(ServiceError):
        SensorIngestionService.ingest_reading(sensor_temp.sensor_code, math.inf)

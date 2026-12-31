"""Tests for sensor device registration and threshold validation."""
import pytest


@pytest.mark.django_db
def test_register_sensor_device_and_normal_reading(api_client, maintenance_engineer, factory_a, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    dev_res = api_client.post(
        "/api/v1/sensors/devices/",
        {
            "sensor_code": "SNS-VIB-99",
            "name": "Spindle Vibration",
            "sensor_type": "vibration",
            "machine": str(machine_a.id),
            "factory": str(factory_a.id),
            "unit": "mm/s",
            "min_threshold": 0.1,
            "max_threshold": 4.0,
        },
        format="json",
    )
    assert dev_res.status_code == 201

    ing_res = api_client.post(
        "/api/v1/sensors/ingest/",
        {"sensor_code": "SNS-VIB-99", "value": 1.8, "source": "rest"},
        format="json",
    )
    assert ing_res.status_code == 201
    assert ing_res.data["is_anomaly"] is False
    machine_a.refresh_from_db()
    assert machine_a.vibration == 1.8

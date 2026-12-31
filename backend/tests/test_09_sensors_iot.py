"""Tests for IoT sensor ingestion, threshold anomaly alerts, and simulator."""
import pytest
from apps.notifications.models import Notification


@pytest.mark.django_db
def test_sensor_ingest_and_threshold_anomaly_alert(api_client, maintenance_engineer, sensor_temp):
    api_client.force_authenticate(user=maintenance_engineer)
    res = api_client.post(
        "/api/v1/sensors/ingest/",
        {"sensor_code": sensor_temp.sensor_code, "value": 95.5, "source": "rest"},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["is_anomaly"] is True
    assert Notification.objects.filter(category="sensor_alert").count() == 1


@pytest.mark.django_db
def test_sensor_ingest_invalid_code_returns_404(api_client, maintenance_engineer):
    api_client.force_authenticate(user=maintenance_engineer)
    res = api_client.post(
        "/api/v1/sensors/ingest/",
        {"sensor_code": "UNKNOWN-SNS", "value": 42.0},
        format="json",
    )
    assert res.status_code == 404


@pytest.mark.django_db
def test_sensor_simulator_generates_readings(api_client, maintenance_engineer, sensor_temp):
    api_client.force_authenticate(user=maintenance_engineer)
    res = api_client.post("/api/v1/sensors/devices/simulate/", {}, format="json")
    assert res.status_code == 201
    assert res.data["simulated_count"] >= 1
    assert res.data["is_simulated"] is True

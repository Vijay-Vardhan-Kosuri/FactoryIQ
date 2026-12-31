"""Tests for PredictiveMaintenanceResult high-risk alert generation."""
import pytest
from apps.notifications.models import Notification
from apps.sensors.models import SensorReading


@pytest.mark.django_db
def test_high_risk_machine_prediction_creates_alert(api_client, maintenance_engineer, machine_a, sensor_temp):
    api_client.force_authenticate(user=maintenance_engineer)
    api_client.post("/api/v1/predictive/train/", {"algorithm": "xgboost"}, format="json")

    machine_a.temperature = 105.0
    machine_a.vibration = 7.5
    machine_a.pressure = 12.0
    machine_a.operating_hours = 14000.0
    machine_a.save()

    for _ in range(6):
        SensorReading.objects.create(
            sensor=sensor_temp,
            machine=machine_a,
            value=105.0,
            unit="°C",
            is_anomaly=True,
            source="rest",
        )

    res = api_client.post("/api/v1/predictive/predict/", {"machine_id": str(machine_a.id)}, format="json")
    assert res.status_code == 201
    assert res.data["risk_level"] in ("high", "critical")
    assert Notification.objects.filter(category="predictive_maintenance").exists()

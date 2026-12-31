"""Tests for Energy sensor accumulation on Machine model."""
import pytest
from apps.sensors.models import MachineSensor
from apps.sensors.services import SensorIngestionService


@pytest.mark.django_db
def test_energy_sensor_accumulates_machine_kwh(factory_a, machine_a):
    initial_kwh = machine_a.energy_consumption_kwh
    MachineSensor.objects.create(
        sensor_code="SNS-ENG-01",
        name="Energy Meter",
        sensor_type="energy",
        machine=machine_a,
        factory=factory_a,
        unit="kWh",
        min_threshold=0.0,
        max_threshold=500.0,
    )
    SensorIngestionService.ingest_reading("SNS-ENG-01", 42.5, source="rest")
    machine_a.refresh_from_db()
    assert machine_a.energy_consumption_kwh == initial_kwh + 42.5

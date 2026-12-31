"""Tests for Celery background tasks for IoT simulation and fleet prediction."""
import pytest
from apps.sensors.tasks import run_fleet_predictive_maintenance, run_iot_sensor_simulation


@pytest.mark.django_db
def test_celery_tasks_execute_synchronously(sensor_temp, machine_a):
    sim_out = run_iot_sensor_simulation()
    assert sim_out["simulated_readings"] >= 1

    pred_out = run_fleet_predictive_maintenance()
    assert pred_out["predicted_machines"] >= 1

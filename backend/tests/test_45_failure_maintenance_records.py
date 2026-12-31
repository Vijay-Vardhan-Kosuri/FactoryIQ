"""Tests for FailureRecord and MaintenanceRecord endpoints."""
import pytest


@pytest.mark.django_db
def test_failure_record_and_maintenance_record_creation(api_client, maintenance_engineer, factory_a, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    fail_res = api_client.post(
        "/api/v1/maintenance/failures/",
        {
            "machine": str(machine_a.id),
            "factory": str(factory_a.id),
            "failure_code": "FAIL-T-01",
            "severity": "critical",
            "component": "Servo Amplifier",
            "root_cause": "Voltage surge",
            "repair_cost": "2200.00",
        },
        format="json",
    )
    assert fail_res.status_code == 201

    rec_res = api_client.post(
        "/api/v1/maintenance/records/",
        {
            "machine": str(machine_a.id),
            "factory": str(factory_a.id),
            "maintenance_type": "corrective",
            "duration_hours": 4.5,
            "cost": "2200.00",
            "summary": "Replaced servo amplifier module",
        },
        format="json",
    )
    assert rec_res.status_code == 201

"""Tests for MaintenanceRequest submission by Machine Operator and FailureRecord logging."""
import pytest


@pytest.mark.django_db
def test_operator_can_submit_maintenance_request(api_client, machine_operator, factory_a, machine_a):
    api_client.force_authenticate(user=machine_operator)
    res = api_client.post(
        "/api/v1/maintenance/requests/",
        {
            "request_code": "MR-OP-101",
            "factory": str(factory_a.id),
            "machine": str(machine_a.id),
            "title": "Coolant leak observed",
            "description": "Minor leak near lower manifold",
            "priority": "high",
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["status"] == "open"

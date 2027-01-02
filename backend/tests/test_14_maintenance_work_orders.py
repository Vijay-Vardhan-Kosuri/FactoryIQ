"""Tests for maintenance requests, work orders, and completion workflow."""
import pytest


@pytest.mark.django_db
def test_maintenance_work_order_lifecycle(api_client, maintenance_engineer, factory_a, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    wo_res = api_client.post(
        "/api/v1/maintenance/work-orders/",
        {
            "work_order_number": "WO-TEST-501",
            "factory": str(factory_a.id),
            "machine": str(machine_a.id),
            "title": "Replace spindle bearing",
            "maintenance_type": "corrective",
            "priority": "high",
            "estimated_cost": "750.00",
        },
        format="json",
    )
    assert wo_res.status_code == 201
    wo_id = wo_res.data["id"]

    comp_res = api_client.post(
        f"/api/v1/maintenance/work-orders/{wo_id}/complete/",
        {"completion_notes": "Replaced SKF bearing", "actual_cost": "720.00", "duration_hours": 3.0},
        format="json",
    )
    assert comp_res.status_code == 200
    assert comp_res.data["status"] == "completed"

# [PR-074] Verify work order creation and completion record logging

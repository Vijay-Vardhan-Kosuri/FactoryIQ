"""Tests for production cost analysis, per-unit cost, and energy consumption."""
from datetime import date
import pytest


@pytest.mark.django_db
def test_create_cost_record_and_summary(api_client, factory_manager, factory_a):
    api_client.force_authenticate(user=factory_manager)
    res = api_client.post(
        "/api/v1/costs/records/",
        {
            "factory": str(factory_a.id),
            "period_date": str(date.today()),
            "raw_material_cost": "10000.00",
            "labor_cost": "5000.00",
            "electricity_cost": "1500.00",
            "machine_operating_cost": "2000.00",
            "maintenance_cost": "500.00",
            "overhead_cost": "1000.00",
            "estimated_total_cost": "19000.00",
            "units_produced": 1000,
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["actual_total_cost"] == 20000.0
    assert res.data["cost_per_unit"] == 20.0
    assert res.data["cost_variance"] == 1000.0

    summary_res = api_client.get("/api/v1/costs/summary/")
    assert summary_res.status_code == 200
    assert summary_res.data["total_actual_cost"] >= 20000.0

# [PR-095] Verify unit cost and actual vs estimated variance

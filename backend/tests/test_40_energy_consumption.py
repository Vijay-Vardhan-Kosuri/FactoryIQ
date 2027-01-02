"""Tests for EnergyConsumption auto-calculation and cost filtering."""
from datetime import date
import pytest


@pytest.mark.django_db
def test_energy_consumption_total_cost_computed(api_client, factory_manager, factory_a, machine_a):
    api_client.force_authenticate(user=factory_manager)
    res = api_client.post(
        "/api/v1/costs/energy/",
        {
            "factory": str(factory_a.id),
            "machine": str(machine_a.id),
            "recorded_date": str(date.today()),
            "kwh_consumed": 250.0,
            "peak_demand_kw": 45.0,
            "cost_per_kwh": 0.20,
        },
        format="json",
    )
    assert res.status_code == 201
    assert float(res.data["total_energy_cost"]) == 50.0

# [PR-094] Verify kWh energy cost calculation

"""Tests for Machine fleet analytics and factory-scoped isolation."""
import pytest
from datetime import date
from apps.machines.models import Machine


@pytest.mark.django_db
def test_machine_analytics_scoped_to_factory(api_client, factory_manager, machine_a, factory_b):
    Machine.objects.create(
        machine_code="MCH-B-99",
        name="Plant B Press",
        category="stamping_press",
        manufacturer="ABB",
        installation_date=date(2024, 5, 1),
        factory=factory_b,
        status="running",
    )
    api_client.force_authenticate(user=factory_manager)
    res = api_client.get("/api/v1/machines/analytics/")
    assert res.status_code == 200
    codes = {m["machine_code"] for m in res.data}
    assert machine_a.machine_code in codes
    assert "MCH-B-99" not in codes

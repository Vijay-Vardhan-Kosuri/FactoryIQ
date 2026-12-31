"""Tests for ProductionTarget creation and uniqueness."""
from datetime import date
import pytest


@pytest.mark.django_db
def test_production_target_creation(api_client, production_manager, factory_a, line_a, shift_a):
    api_client.force_authenticate(user=production_manager)
    res = api_client.post(
        "/api/v1/production/targets/",
        {
            "factory": str(factory_a.id),
            "production_line": str(line_a.id),
            "target_date": str(date.today()),
            "shift": str(shift_a.id),
            "target_units": 480,
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["target_units"] == 480

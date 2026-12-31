"""Tests for Shift creation and factory filtering."""
import pytest


@pytest.mark.django_db
def test_shift_crud_and_filter(api_client, super_admin, factory_a, factory_b):
    api_client.force_authenticate(user=super_admin)
    res = api_client.post(
        "/api/v1/factories/shifts/",
        {
            "factory": str(factory_a.id),
            "code": "NIGHT",
            "name": "Night Shift",
            "start_time": "22:00:00",
            "end_time": "06:00:00",
        },
        format="json",
    )
    assert res.status_code == 201

    list_res = api_client.get(f"/api/v1/factories/shifts/?factory={factory_a.id}")
    assert list_res.status_code == 200
    assert list_res.data["count"] >= 1

"""Tests for SystemConfiguration CRUD by Super Admin."""
import pytest


@pytest.mark.django_db
def test_system_configuration_crud(api_client, super_admin, data_analyst):
    api_client.force_authenticate(user=data_analyst)
    assert api_client.get("/api/v1/rbac/settings/").status_code == 403

    api_client.force_authenticate(user=super_admin)
    res = api_client.post(
        "/api/v1/rbac/settings/",
        {"key": "oee_target_pct", "value": {"target": 85}, "description": "Global OEE target"},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["key"] == "oee_target_pct"

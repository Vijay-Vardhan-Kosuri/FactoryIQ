"""Tests for deactivated user login rejection and reactivation."""
import pytest


@pytest.mark.django_db
def test_inactive_user_cannot_login(api_client, super_admin, machine_operator):
    machine_operator.is_active = False
    machine_operator.save(update_fields=["is_active"])

    res = api_client.post(
        "/api/v1/auth/login/",
        {"email": machine_operator.email, "password": "TestPass123!"},
        format="json",
    )
    assert res.status_code == 403
    assert res.data["error"]["code"] == "account_inactive"


@pytest.mark.django_db
def test_super_admin_toggle_user_active(api_client, super_admin, machine_operator):
    api_client.force_authenticate(user=super_admin)
    res = api_client.post(f"/api/v1/auth/users/{machine_operator.id}/toggle_active/")
    assert res.status_code == 200
    assert res.data["is_active"] is False

    res2 = api_client.post(f"/api/v1/auth/users/{machine_operator.id}/toggle_active/")
    assert res2.status_code == 200
    assert res2.data["is_active"] is True

"""Tests for wrong current password rejection on change-password."""
import pytest


@pytest.mark.django_db
def test_change_password_wrong_old_password_rejected(api_client, machine_operator):
    api_client.force_authenticate(user=machine_operator)
    res = api_client.post(
        "/api/v1/auth/change-password/",
        {"old_password": "NotThePassword!", "new_password": "NewStrongPass999!"},
        format="json",
    )
    assert res.status_code == 400
    assert res.data["error"]["code"] == "invalid_password"

"""Tests for JWT login, failed login tracking, and account lockout."""
import pytest
from apps.accounts.models import LoginHistory


@pytest.mark.django_db
def test_login_success_returns_jwt_and_logs_history(api_client, super_admin):
    res = api_client.post(
        "/api/v1/auth/login/",
        {"email": super_admin.email, "password": "TestPass123!"},
        format="json",
    )
    assert res.status_code == 200
    assert "access" in res.data
    assert "refresh" in res.data
    assert res.data["user"]["email"] == super_admin.email
    assert LoginHistory.objects.filter(user=super_admin, success=True).count() == 1


@pytest.mark.django_db
def test_login_lockout_after_five_failures(api_client, super_admin):
    for _ in range(5):
        res = api_client.post(
            "/api/v1/auth/login/",
            {"email": super_admin.email, "password": "WrongPassword!"},
            format="json",
        )
        assert res.status_code == 401

    locked_res = api_client.post(
        "/api/v1/auth/login/",
        {"email": super_admin.email, "password": "TestPass123!"},
        format="json",
    )
    assert locked_res.status_code == 423
    assert locked_res.data["error"]["code"] == "account_locked"
    assert LoginHistory.objects.filter(user=super_admin, success=False).count() == 6

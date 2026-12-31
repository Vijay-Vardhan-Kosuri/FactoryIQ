"""Tests for UserActivity and LoginHistory endpoints."""
import pytest


@pytest.mark.django_db
def test_login_history_and_activities_endpoints(api_client, super_admin):
    api_client.post(
        "/api/v1/auth/login/",
        {"email": super_admin.email, "password": "TestPass123!"},
        format="json",
    )
    api_client.force_authenticate(user=super_admin)
    hist_res = api_client.get("/api/v1/auth/users/login-history/")
    assert hist_res.status_code == 200
    assert len(hist_res.data) >= 1

    act_res = api_client.get("/api/v1/auth/users/activities/")
    assert act_res.status_code == 200
    assert len(act_res.data) >= 1

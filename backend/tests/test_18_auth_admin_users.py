"""Tests for Super Admin self-deactivation prevention and user creation."""
import pytest


@pytest.mark.django_db
def test_super_admin_cannot_deactivate_self(api_client, super_admin):
    api_client.force_authenticate(user=super_admin)
    res = api_client.post(f"/api/v1/auth/users/{super_admin.id}/toggle_active/")
    assert res.status_code == 400
    assert res.data["error"]["code"] == "self_deactivate"


@pytest.mark.django_db
def test_super_admin_creates_user_and_logs_audit(api_client, super_admin):
    api_client.force_authenticate(user=super_admin)
    res = api_client.post(
        "/api/v1/auth/users/",
        {
            "email": "created.eng@plant.io",
            "username": "created_eng",
            "password": "StrongPassword123!",
            "job_title": "Controls Engineer",
        },
        format="json",
    )
    assert res.status_code == 201
    audit_res = api_client.get("/api/v1/rbac/audit-logs/?action=user_created")
    assert audit_res.status_code == 200
    assert audit_res.data["count"] >= 1

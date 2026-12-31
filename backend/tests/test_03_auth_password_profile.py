"""Tests for logout, token blacklisting, profile update, and password workflows."""
import pytest


@pytest.mark.django_db
def test_profile_and_change_password(api_client, factory_manager):
    api_client.force_authenticate(user=factory_manager)
    res = api_client.get("/api/v1/auth/profile/")
    assert res.status_code == 200
    assert res.data["email"] == factory_manager.email

    patch_res = api_client.patch("/api/v1/auth/profile/", {"job_title": "Plant Lead"}, format="json")
    assert patch_res.status_code == 200
    assert patch_res.data["job_title"] == "Plant Lead"

    pwd_res = api_client.post(
        "/api/v1/auth/change-password/",
        {"old_password": "TestPass123!", "new_password": "NewStrongPass456!"},
        format="json",
    )
    assert pwd_res.status_code == 200

    api_client.force_authenticate(user=None)
    login_res = api_client.post(
        "/api/v1/auth/login/",
        {"email": factory_manager.email, "password": "NewStrongPass456!"},
        format="json",
    )
    assert login_res.status_code == 200


@pytest.mark.django_db
def test_password_reset_workflow(api_client, machine_operator):
    req_res = api_client.post(
        "/api/v1/auth/password-reset/",
        {"email": machine_operator.email},
        format="json",
    )
    assert req_res.status_code == 200
    token = req_res.data["reset_token"]

    confirm_res = api_client.post(
        "/api/v1/auth/password-reset/confirm/",
        {"token": token, "new_password": "ResetStrongPass789!"},
        format="json",
    )
    assert confirm_res.status_code == 200

    login_res = api_client.post(
        "/api/v1/auth/login/",
        {"email": machine_operator.email, "password": "ResetStrongPass789!"},
        format="json",
    )
    assert login_res.status_code == 200

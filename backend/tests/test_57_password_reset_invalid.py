"""Tests for expired and invalid password reset tokens."""
import uuid
import pytest


@pytest.mark.django_db
def test_invalid_password_reset_token_rejected(api_client):
    res = api_client.post(
        "/api/v1/auth/password-reset/confirm/",
        {"token": str(uuid.uuid4()), "new_password": "StrongPassword999!"},
        format="json",
    )
    assert res.status_code == 400
    assert res.data["error"]["code"] == "invalid_token"

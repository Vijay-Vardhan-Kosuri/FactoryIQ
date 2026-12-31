"""Tests for user registration and duplicate validation."""
import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_register_user_success(api_client):
    res = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": "newuser@plant.io",
            "username": "newuser",
            "password": "StrongPassword123!",
            "first_name": "Alex",
            "last_name": "Rivera",
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["email"] == "newuser@plant.io"
    assert res.data["username"] == "newuser"


@pytest.mark.django_db
def test_register_duplicate_email_rejected(api_client):
    payload = {
        "email": "dup@plant.io",
        "username": "user1",
        "password": "StrongPassword123!",
    }
    assert api_client.post("/api/v1/auth/register/", payload, format="json").status_code == 201
    payload["username"] = "user2"
    res = api_client.post("/api/v1/auth/register/", payload, format="json")
    assert res.status_code == 400
    assert res.data["error"]["code"] == "email_exists"


@pytest.mark.django_db
def test_register_duplicate_username_rejected(api_client):
    payload = {
        "email": "u1@plant.io",
        "username": "same_user",
        "password": "StrongPassword123!",
    }
    assert api_client.post("/api/v1/auth/register/", payload, format="json").status_code == 201
    payload["email"] = "u2@plant.io"
    res = api_client.post("/api/v1/auth/register/", payload, format="json")
    assert res.status_code == 400
    assert res.data["error"]["code"] == "username_exists"

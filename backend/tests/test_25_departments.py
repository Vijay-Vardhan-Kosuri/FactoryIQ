"""Tests for Department uniqueness constraints and factory scoping."""
import pytest


@pytest.mark.django_db
def test_department_creation_and_duplicate_code_conflict(api_client, super_admin, factory_a):
    api_client.force_authenticate(user=super_admin)
    res1 = api_client.post(
        "/api/v1/factories/departments/",
        {"factory": str(factory_a.id), "code": "STAMP", "name": "Stamping"},
        format="json",
    )
    assert res1.status_code == 201

    res2 = api_client.post(
        "/api/v1/factories/departments/",
        {"factory": str(factory_a.id), "code": "STAMP", "name": "Stamping Dup"},
        format="json",
    )
    assert res2.status_code in (400, 409)

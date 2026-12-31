"""Tests for Quality Inspector RBAC restrictions on cost and admin modules."""
import pytest


@pytest.mark.django_db
def test_quality_inspector_restricted_from_costs_and_rbac(api_client, quality_inspector):
    api_client.force_authenticate(user=quality_inspector)
    assert api_client.get("/api/v1/costs/records/").status_code == 403
    assert api_client.get("/api/v1/rbac/roles/").status_code == 403
    assert api_client.get("/api/v1/quality/inspections/").status_code == 200

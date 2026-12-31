"""Tests for Fleet-wide predictive maintenance scoring endpoint."""
import pytest


@pytest.mark.django_db
def test_fleet_wide_predictive_maintenance(api_client, maintenance_engineer, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    res = api_client.post("/api/v1/predictive/predict/", {}, format="json")
    assert res.status_code == 201
    assert isinstance(res.data, list)
    assert len(res.data) >= 1

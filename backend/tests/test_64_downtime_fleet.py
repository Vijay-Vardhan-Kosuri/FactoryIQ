"""Tests for Fleet-wide downtime prediction endpoint."""
import pytest


@pytest.mark.django_db
def test_fleet_wide_downtime_prediction(api_client, maintenance_engineer, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    res = api_client.post("/api/v1/downtime/predict/", {}, format="json")
    assert res.status_code == 201
    assert isinstance(res.data, list)
    assert len(res.data) >= 1

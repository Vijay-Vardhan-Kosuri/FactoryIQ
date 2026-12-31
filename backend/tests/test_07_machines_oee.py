"""Tests for Machine registration, status transitions, and OEE analytics."""
import pytest


@pytest.mark.django_db
def test_machine_oee_and_status_update(api_client, maintenance_engineer, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    oee_res = api_client.get(f"/api/v1/machines/{machine_a.id}/oee/")
    assert oee_res.status_code == 200
    assert 0 <= oee_res.data["oee_pct"] <= 100
    assert "availability_pct" in oee_res.data
    assert "performance_pct" in oee_res.data
    assert "quality_pct" in oee_res.data

    st_res = api_client.post(
        f"/api/v1/machines/{machine_a.id}/update-status/",
        {"status": "under_maintenance"},
        format="json",
    )
    assert st_res.status_code == 200
    assert st_res.data["status"] == "under_maintenance"


@pytest.mark.django_db
def test_machine_invalid_status_rejected(api_client, maintenance_engineer, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    res = api_client.post(
        f"/api/v1/machines/{machine_a.id}/update-status/",
        {"status": "exploding"},
        format="json",
    )
    assert res.status_code == 400

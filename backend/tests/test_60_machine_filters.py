"""Tests for Machine status filter and category filter."""
import pytest


@pytest.mark.django_db
def test_machine_filters_by_status_and_category(api_client, maintenance_engineer, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    res = api_client.get("/api/v1/machines/?status=running&category=cnc_mill")
    assert res.status_code == 200
    assert res.data["count"] == 1

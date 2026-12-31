"""Tests for ProductionLine filtering and status validation."""
import pytest


@pytest.mark.django_db
def test_production_line_filter_by_status(api_client, production_manager, line_a):
    api_client.force_authenticate(user=production_manager)
    res = api_client.get("/api/v1/factories/lines/?status=active")
    assert res.status_code == 200
    assert any(item["id"] == str(line_a.id) for item in res.data["results"])

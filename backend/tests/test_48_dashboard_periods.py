"""Tests for executive dashboard period filters (daily, weekly, monthly, yearly)."""
import pytest


@pytest.mark.django_db
@pytest.mark.parametrize("period", ["daily", "weekly", "monthly", "yearly"])
def test_dashboard_period_filters(api_client, super_admin, factory_a, period):
    api_client.force_authenticate(user=super_admin)
    res = api_client.get(f"/api/v1/reports/dashboard/?period={period}&factory={factory_a.id}")
    assert res.status_code == 200
    assert "kpis" in res.data

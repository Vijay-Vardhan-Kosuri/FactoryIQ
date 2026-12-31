"""Tests for all 9 BI report types via preview endpoint."""
import pytest

REPORT_TYPES = [
    "production_performance",
    "machine_utilization",
    "equipment_failures",
    "predictive_maintenance",
    "downtime_analysis",
    "production_costs",
    "quality_performance",
    "energy_consumption",
    "factory_comparisons",
]


@pytest.mark.django_db
@pytest.mark.parametrize("report_type", REPORT_TYPES)
def test_all_report_types_preview(api_client, data_analyst, factory_a, report_type):
    api_client.force_authenticate(user=data_analyst)
    res = api_client.get(f"/api/v1/reports/preview/?type={report_type}")
    assert res.status_code == 200
    assert res.data["report_type"] == report_type
    assert len(res.data["headers"]) >= 5

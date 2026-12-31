"""Tests for report RBAC enforcement (Operator denied BI reports)."""
import pytest


@pytest.mark.django_db
def test_operator_cannot_access_bi_reports(api_client, machine_operator):
    api_client.force_authenticate(user=machine_operator)
    assert api_client.get("/api/v1/reports/preview/?type=production_costs").status_code == 403
    assert api_client.get("/api/v1/reports/export/?type=production_costs&export_format=csv").status_code == 403

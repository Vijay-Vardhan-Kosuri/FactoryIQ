"""Tests for executive dashboard, report preview, and CSV/Excel/PDF exports."""
import pytest


@pytest.mark.django_db
def test_executive_dashboard_and_exports(api_client, data_analyst, factory_a, machine_a):
    api_client.force_authenticate(user=data_analyst)
    dash = api_client.get("/api/v1/reports/dashboard/?period=monthly")
    assert dash.status_code == 200
    assert "kpis" in dash.data
    assert dash.data["kpis"]["total_factories"] >= 1

    csv_res = api_client.get("/api/v1/reports/export/?type=machine_utilization&export_format=csv")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res["Content-Type"]

    xlsx_res = api_client.get("/api/v1/reports/export/?type=machine_utilization&export_format=xlsx")
    assert xlsx_res.status_code == 200
    assert "spreadsheetml" in xlsx_res["Content-Type"]

    pdf_res = api_client.get("/api/v1/reports/export/?type=machine_utilization&export_format=pdf")
    assert pdf_res.status_code == 200
    assert "application/pdf" in pdf_res["Content-Type"]

# [PR-108] Verify CSV, Excel (.xlsx), and PDF report generation

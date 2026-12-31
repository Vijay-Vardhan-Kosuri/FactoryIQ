"""Tests for quality inspections, defect tracking, and approval workflow."""
import pytest
from apps.quality.models import Product


@pytest.mark.django_db
def test_quality_inspection_and_approval(api_client, quality_inspector, factory_a):
    product = Product.objects.create(sku="SKU-Q-01", name="Quality Widget", unit_price=50.0)
    api_client.force_authenticate(user=quality_inspector)
    res = api_client.post(
        "/api/v1/quality/inspections/",
        {
            "inspection_code": "INSP-T-101",
            "product": str(product.id),
            "factory": str(factory_a.id),
            "inspected_units": 100,
            "accepted_units": 95,
            "rejected_units": 5,
            "rework_units": 2,
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["defect_rate_pct"] == 5.0
    assert res.data["first_pass_yield_pct"] == 93.0

    app_res = api_client.post(
        f"/api/v1/quality/inspections/{res.data['id']}/approve/",
        {"approval_status": "approved"},
        format="json",
    )
    assert app_res.status_code == 200
    assert app_res.data["approval_status"] == "approved"


@pytest.mark.django_db
def test_quality_inspection_invalid_counts_rejected(api_client, quality_inspector, factory_a):
    product = Product.objects.create(sku="SKU-Q-02", name="Widget 2", unit_price=50.0)
    api_client.force_authenticate(user=quality_inspector)
    res = api_client.post(
        "/api/v1/quality/inspections/",
        {
            "inspection_code": "INSP-T-102",
            "product": str(product.id),
            "factory": str(factory_a.id),
            "inspected_units": 50,
            "accepted_units": 40,
            "rejected_units": 20,
        },
        format="json",
    )
    assert res.status_code == 400

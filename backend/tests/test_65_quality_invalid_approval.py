"""Tests for Quality inspection invalid approval decision rejection."""
import pytest
from apps.quality.models import Product, ProductInspection


@pytest.mark.django_db
def test_invalid_quality_approval_decision_rejected(api_client, quality_inspector, factory_a):
    prod = Product.objects.create(sku="SKU-INV-Q", name="Item", unit_price=10.0)
    insp = ProductInspection.objects.create(
        inspection_code="INSP-INV-Q",
        product=prod,
        factory=factory_a,
        inspected_units=10,
        accepted_units=10,
        rejected_units=0,
    )
    api_client.force_authenticate(user=quality_inspector)
    res = api_client.post(
        f"/api/v1/quality/inspections/{insp.id}/approve/",
        {"approval_status": "invalid_choice"},
        format="json",
    )
    assert res.status_code == 400

# [PR-089] Verify invalid quality approval decision rejection

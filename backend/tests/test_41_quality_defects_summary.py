"""Tests for DefectRecord creation and QualitySummary aggregation."""
import pytest
from apps.quality.models import Product, ProductInspection


@pytest.mark.django_db
def test_defect_record_and_quality_summary(api_client, quality_inspector, factory_a):
    product = Product.objects.create(sku="SKU-DEF-1", name="Brake Disc", unit_price=80.0)
    insp = ProductInspection.objects.create(
        inspection_code="INSP-DEF-1",
        product=product,
        factory=factory_a,
        inspector=quality_inspector,
        inspected_units=100,
        accepted_units=92,
        rejected_units=8,
    )
    api_client.force_authenticate(user=quality_inspector)
    def_res = api_client.post(
        "/api/v1/quality/defects/",
        {
            "inspection": str(insp.id),
            "factory": str(factory_a.id),
            "product": str(product.id),
            "category": "dimensional",
            "severity": "major",
            "quantity": 8,
            "description": "Outer diameter out of tolerance",
        },
        format="json",
    )
    assert def_res.status_code == 201

    sum_res = api_client.get("/api/v1/quality/summary/")
    assert sum_res.status_code == 200
    assert sum_res.data["total_rejected"] == 8
    assert sum_res.data["defect_rate_pct"] == 8.0

# [PR-083] Verify defect categorization and summary aggregation

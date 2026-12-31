"""Tests for ProductionOrder invalid status transition."""
from datetime import timedelta
import pytest
from django.utils import timezone
from apps.production.models import ProductionOrder


@pytest.mark.django_db
def test_production_order_invalid_status_rejected(api_client, production_manager, factory_a, line_a):
    now = timezone.now()
    order = ProductionOrder.objects.create(
        order_number="PO-INV-01",
        product_name="Gear",
        product_sku="SKU-G1",
        factory=factory_a,
        production_line=line_a,
        target_quantity=100,
        scheduled_start=now,
        scheduled_end=now + timedelta(days=1),
    )
    api_client.force_authenticate(user=production_manager)
    res = api_client.post(f"/api/v1/production/orders/{order.id}/update-status/", {"status": "unknown"}, format="json")
    assert res.status_code == 400

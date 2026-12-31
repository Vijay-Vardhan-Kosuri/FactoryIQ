"""Tests for Machine Operator permissions on production recording."""
from datetime import timedelta
import pytest
from django.utils import timezone
from apps.production.models import ProductionOrder


@pytest.mark.django_db
def test_operator_can_record_output_but_cannot_create_order(api_client, machine_operator, factory_a, line_a):
    now = timezone.now()
    order = ProductionOrder.objects.create(
        order_number="PO-OP-01",
        product_name="Piston",
        product_sku="SKU-P1",
        factory=factory_a,
        production_line=line_a,
        target_quantity=200,
        scheduled_start=now,
        scheduled_end=now + timedelta(days=1),
    )
    api_client.force_authenticate(user=machine_operator)
    deny_res = api_client.post(
        "/api/v1/production/orders/",
        {"order_number": "PO-DENY", "product_name": "X", "product_sku": "X", "factory": str(factory_a.id), "production_line": str(line_a.id), "target_quantity": 10, "scheduled_start": now.isoformat(), "scheduled_end": now.isoformat()},
        format="json",
    )
    assert deny_res.status_code == 403

    rec_res = api_client.post(
        "/api/v1/production/records/",
        {"production_order": str(order.id), "quantity_produced": 25, "quantity_defective": 1},
        format="json",
    )
    assert rec_res.status_code == 201

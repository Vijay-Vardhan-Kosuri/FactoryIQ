"""Tests for ProductionOrder auto-completion and cancelled order rejection."""
from datetime import timedelta
import pytest
from django.utils import timezone


@pytest.mark.django_db
def test_production_order_auto_completes_on_target_reached(api_client, production_manager, factory_a, line_a):
    api_client.force_authenticate(user=production_manager)
    now = timezone.now()
    order_res = api_client.post(
        "/api/v1/production/orders/",
        {
            "order_number": "PO-AUTO-01",
            "product_name": "Rotor",
            "product_sku": "SKU-ROT-1",
            "factory": str(factory_a.id),
            "production_line": str(line_a.id),
            "target_quantity": 100,
            "scheduled_start": now.isoformat(),
            "scheduled_end": (now + timedelta(days=1)).isoformat(),
        },
        format="json",
    )
    oid = order_res.data["id"]

    api_client.post(
        "/api/v1/production/records/",
        {"production_order": oid, "quantity_produced": 100, "quantity_defective": 0},
        format="json",
    )
    get_res = api_client.get(f"/api/v1/production/orders/{oid}/")
    assert get_res.data["status"] == "completed"
    assert get_res.data["completion_percentage"] == 100.0

"""Tests for ProductionOrder lifecycle, ProductionRecord, and completion percentage."""
from datetime import timedelta
import pytest
from django.utils import timezone


@pytest.mark.django_db
def test_production_order_and_output_recording(api_client, production_manager, factory_a, line_a):
    api_client.force_authenticate(user=production_manager)
    now = timezone.now()
    order_res = api_client.post(
        "/api/v1/production/orders/",
        {
            "order_number": "PO-TEST-001",
            "product_name": "Gearbox Shaft",
            "product_sku": "SKU-GB-01",
            "factory": str(factory_a.id),
            "production_line": str(line_a.id),
            "target_quantity": 100,
            "priority": "high",
            "scheduled_start": now.isoformat(),
            "scheduled_end": (now + timedelta(days=1)).isoformat(),
        },
        format="json",
    )
    assert order_res.status_code == 201
    order_id = order_res.data["id"]

    rec_res = api_client.post(
        "/api/v1/production/records/",
        {
            "production_order": order_id,
            "quantity_produced": 60,
            "quantity_defective": 2,
            "wip_units": 15,
        },
        format="json",
    )
    assert rec_res.status_code == 201

    updated = api_client.get(f"/api/v1/production/orders/{order_id}/")
    assert updated.data["produced_quantity"] == 60
    assert updated.data["completion_percentage"] == 60.0
    assert updated.data["status"] == "in_progress"


@pytest.mark.django_db
def test_production_record_defects_exceeding_produced_rejected(api_client, production_manager, factory_a, line_a):
    api_client.force_authenticate(user=production_manager)
    now = timezone.now()
    order_res = api_client.post(
        "/api/v1/production/orders/",
        {
            "order_number": "PO-TEST-002",
            "product_name": "Shaft",
            "product_sku": "SKU-2",
            "factory": str(factory_a.id),
            "production_line": str(line_a.id),
            "target_quantity": 50,
            "scheduled_start": now.isoformat(),
            "scheduled_end": (now + timedelta(days=1)).isoformat(),
        },
        format="json",
    )
    res = api_client.post(
        "/api/v1/production/records/",
        {
            "production_order": order_res.data["id"],
            "quantity_produced": 10,
            "quantity_defective": 20,
        },
        format="json",
    )
    assert res.status_code == 400

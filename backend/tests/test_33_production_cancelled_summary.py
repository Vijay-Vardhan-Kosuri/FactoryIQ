"""Tests for cancelled production order rejection and summary endpoint."""
from datetime import timedelta
import pytest
from django.utils import timezone


@pytest.mark.django_db
def test_cancelled_order_rejects_output_and_summary_returns_data(api_client, production_manager, factory_a, line_a):
    api_client.force_authenticate(user=production_manager)
    now = timezone.now()
    order = api_client.post(
        "/api/v1/production/orders/",
        {
            "order_number": "PO-CANC-01",
            "product_name": "Valve",
            "product_sku": "SKU-V1",
            "factory": str(factory_a.id),
            "production_line": str(line_a.id),
            "target_quantity": 50,
            "scheduled_start": now.isoformat(),
            "scheduled_end": (now + timedelta(days=1)).isoformat(),
        },
        format="json",
    )
    oid = order.data["id"]
    api_client.post(f"/api/v1/production/orders/{oid}/update-status/", {"status": "cancelled"}, format="json")

    rec_res = api_client.post(
        "/api/v1/production/records/",
        {"production_order": oid, "quantity_produced": 10},
        format="json",
    )
    assert rec_res.status_code == 400
    assert rec_res.data["error"]["code"] == "order_cancelled"

    sum_res = api_client.get("/api/v1/production/summary/")
    assert sum_res.status_code == 200
    assert "produced_today" in sum_res.data

"""Tests for downtime records, duration calculation, and ML downtime prediction."""
from datetime import timedelta
import pytest
from django.utils import timezone


@pytest.mark.django_db
def test_downtime_record_and_prediction(api_client, maintenance_engineer, factory_a, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    start = timezone.now() - timedelta(minutes=90)
    end = timezone.now()
    res = api_client.post(
        "/api/v1/downtime/records/",
        {
            "factory": str(factory_a.id),
            "machine": str(machine_a.id),
            "downtime_type": "unplanned",
            "root_cause_category": "thermal",
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "estimated_cost": "1200.00",
        },
        format="json",
    )
    assert res.status_code == 201
    assert abs(res.data["duration_minutes"] - 90.0) < 1.0

    pred_res = api_client.post("/api/v1/downtime/predict/", {"machine_id": str(machine_a.id)}, format="json")
    assert pred_res.status_code == 201
    assert 0 <= pred_res.data["downtime_probability"] <= 100

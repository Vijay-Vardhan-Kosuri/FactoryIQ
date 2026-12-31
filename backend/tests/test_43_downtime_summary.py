"""Tests for DowntimeSummary aggregation by root cause and type."""
from datetime import timedelta
import pytest
from django.utils import timezone
from apps.downtime.models import DowntimeRecord


@pytest.mark.django_db
def test_downtime_summary_aggregation(api_client, maintenance_engineer, factory_a, machine_a):
    start = timezone.now() - timedelta(hours=3)
    DowntimeRecord.objects.create(
        factory=factory_a,
        machine=machine_a,
        downtime_type="planned",
        root_cause_category="scheduled_pm",
        start_time=start,
        end_time=start + timedelta(minutes=60),
        estimated_cost=300,
    )
    api_client.force_authenticate(user=maintenance_engineer)
    res = api_client.get("/api/v1/downtime/summary/")
    assert res.status_code == 200
    assert res.data["total_downtime_hours"] == 1.0
    assert res.data["incident_count"] == 1

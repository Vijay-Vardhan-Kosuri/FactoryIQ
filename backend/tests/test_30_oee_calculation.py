"""Tests for OEE calculation with downtime and production records."""
from datetime import timedelta
import pytest
from django.utils import timezone
from apps.downtime.models import DowntimeRecord
from apps.machines.services import MachineAnalyticsService


@pytest.mark.django_db
def test_oee_reflects_downtime_hours(factory_a, machine_a):
    start = timezone.now() - timedelta(hours=10)
    DowntimeRecord.objects.create(
        factory=factory_a,
        machine=machine_a,
        downtime_type="breakdown",
        root_cause_category="mechanical",
        start_time=start,
        end_time=start + timedelta(hours=4),
    )
    oee = MachineAnalyticsService.calculate_oee(machine_a, days=1)
    assert oee["downtime_hours"] == 4.0
    assert oee["availability_pct"] < 100.0

# [PR-046] Verify availability reduction from recorded downtime

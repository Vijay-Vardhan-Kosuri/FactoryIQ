"""Tests for health check endpoint and notifications API."""
import pytest
from apps.notifications.views import NotificationService


@pytest.mark.django_db
def test_health_check_and_notifications(api_client, super_admin, factory_a):
    health = api_client.get("/api/v1/health/")
    assert health.status_code == 200
    assert health.data["status"] == "healthy"

    notif = NotificationService.create_alert(
        title="Test Alert", message="Check machine", severity="warning", factory=factory_a
    )
    api_client.force_authenticate(user=super_admin)
    res = api_client.post(f"/api/v1/notifications/{notif.id}/mark-read/")
    assert res.status_code == 200
    assert res.data["is_read"] is True

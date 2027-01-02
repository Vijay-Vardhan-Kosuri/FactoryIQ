"""Tests for mark-all-read notifications and unauthenticated rejection."""
import pytest
from apps.notifications.views import NotificationService


@pytest.mark.django_db
def test_mark_all_notifications_read_and_unauth_denied(api_client, super_admin, factory_a):
    assert api_client.get("/api/v1/notifications/").status_code == 401
    NotificationService.create_alert("Alert 1", "Msg 1", factory=factory_a)
    NotificationService.create_alert("Alert 2", "Msg 2", factory=factory_a)

    api_client.force_authenticate(user=super_admin)
    res = api_client.post("/api/v1/notifications/mark-all-read/")
    assert res.status_code == 200

    list_res = api_client.get("/api/v1/notifications/?is_read=false")
    assert list_res.data["count"] == 0

# [PR-104] Verify bulk mark-all-read and unauthenticated rejection

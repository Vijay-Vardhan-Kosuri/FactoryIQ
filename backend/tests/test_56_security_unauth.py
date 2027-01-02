"""Tests for unauthenticated access rejection across protected endpoints."""
import pytest

PROTECTED_URLS = [
    "/api/v1/auth/profile/",
    "/api/v1/factories/",
    "/api/v1/machines/",
    "/api/v1/production/orders/",
    "/api/v1/sensors/devices/",
    "/api/v1/predictive/results/",
    "/api/v1/costs/summary/",
    "/api/v1/quality/summary/",
    "/api/v1/downtime/summary/",
    "/api/v1/maintenance/work-orders/",
    "/api/v1/reports/dashboard/",
]


@pytest.mark.django_db
@pytest.mark.parametrize("url", PROTECTED_URLS)
def test_unauthenticated_requests_return_401(api_client, url):
    res = api_client.get(url)
    assert res.status_code == 401

# [PR-112] Verify 401 enforcement across all protected API endpoints

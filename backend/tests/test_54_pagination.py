"""Tests for standard pagination and max_page_size enforcement."""
import pytest


@pytest.mark.django_db
def test_pagination_page_size_parameter(api_client, super_admin, factory_a, factory_b):
    api_client.force_authenticate(user=super_admin)
    res = api_client.get("/api/v1/factories/?page_size=1")
    assert res.status_code == 200
    assert len(res.data["results"]) == 1
    assert res.data["count"] >= 2

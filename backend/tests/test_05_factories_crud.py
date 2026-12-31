"""Tests for Factory CRUD, soft delete, and permission enforcement."""
import pytest
from apps.factories.models import Factory


@pytest.mark.django_db
def test_super_admin_creates_and_soft_deletes_factory(api_client, super_admin):
    api_client.force_authenticate(user=super_admin)
    res = api_client.post(
        "/api/v1/factories/",
        {
            "code": "FAC-NEW-99",
            "name": "New Test Plant",
            "location": "Chicago, IL",
            "country": "United States",
            "industry_type": "Automotive",
            "capacity_units_per_day": 1500,
        },
        format="json",
    )
    assert res.status_code == 201
    fid = res.data["id"]

    del_res = api_client.delete(f"/api/v1/factories/{fid}/")
    assert del_res.status_code == 204
    assert Factory.objects.filter(id=fid).count() == 0
    assert Factory.all_objects.filter(id=fid, is_deleted=True).count() == 1


@pytest.mark.django_db
def test_data_analyst_cannot_create_factory(api_client, data_analyst):
    api_client.force_authenticate(user=data_analyst)
    res = api_client.post(
        "/api/v1/factories/",
        {"code": "FAC-DENY", "name": "Denied", "location": "NY"},
        format="json",
    )
    assert res.status_code == 403

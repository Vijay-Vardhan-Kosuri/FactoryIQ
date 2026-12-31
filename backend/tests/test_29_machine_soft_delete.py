"""Tests for Machine soft deletion and search filtering."""
import pytest
from apps.machines.models import Machine


@pytest.mark.django_db
def test_machine_soft_delete_and_search(api_client, super_admin, machine_a):
    api_client.force_authenticate(user=super_admin)
    search_res = api_client.get("/api/v1/machines/?search=MCH-T01")
    assert search_res.status_code == 200
    assert search_res.data["count"] == 1

    del_res = api_client.delete(f"/api/v1/machines/{machine_a.id}/")
    assert del_res.status_code == 204
    assert Machine.objects.filter(id=machine_a.id).count() == 0
    assert Machine.all_objects.filter(id=machine_a.id, is_deleted=True).count() == 1

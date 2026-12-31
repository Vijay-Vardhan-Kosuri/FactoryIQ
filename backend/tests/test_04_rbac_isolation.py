"""Tests for RBAC permission enforcement, privilege escalation prevention, and factory isolation."""
import pytest
from apps.authorization.models import Role


@pytest.mark.django_db
def test_operator_cannot_access_user_management(api_client, machine_operator):
    api_client.force_authenticate(user=machine_operator)
    res = api_client.get("/api/v1/auth/users/")
    assert res.status_code == 403


@pytest.mark.django_db
def test_super_admin_can_manage_users_and_assign_roles(api_client, super_admin, machine_operator, factory_a):
    api_client.force_authenticate(user=super_admin)
    prod_role = Role.objects.get(code=Role.PRODUCTION_MANAGER)
    res = api_client.post(
        "/api/v1/rbac/assignments/",
        {"user": str(machine_operator.id), "role": str(prod_role.id), "factory": str(factory_a.id)},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["role_code"] == Role.PRODUCTION_MANAGER


@pytest.mark.django_db
def test_factory_manager_isolated_to_assigned_factory(api_client, factory_manager, factory_a, factory_b):
    api_client.force_authenticate(user=factory_manager)
    res = api_client.get("/api/v1/factories/")
    assert res.status_code == 200
    returned_ids = {item["id"] for item in res.data["results"]}
    assert str(factory_a.id) in returned_ids
    assert str(factory_b.id) not in returned_ids

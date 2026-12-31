"""Tests for RBAC privilege escalation prevention."""
import pytest
from apps.authorization.models import Role
from apps.authorization.services import RBACService
from apps.core.exceptions import ServiceError


@pytest.mark.django_db
def test_non_super_admin_cannot_assign_role_via_service(factory_manager, machine_operator, factory_a):
    admin_role = Role.objects.get(code=Role.SUPER_ADMIN)
    with pytest.raises(ServiceError) as exc:
        RBACService.assign_role(factory_manager, machine_operator, admin_role, factory=factory_a)
    assert exc.value.code == "privilege_escalation_blocked"


@pytest.mark.django_db
def test_non_super_admin_cannot_access_rbac_endpoints(api_client, production_manager):
    api_client.force_authenticate(user=production_manager)
    assert api_client.get("/api/v1/rbac/roles/").status_code == 403
    assert api_client.get("/api/v1/rbac/permissions/").status_code == 403
    assert api_client.get("/api/v1/rbac/audit-logs/").status_code == 403

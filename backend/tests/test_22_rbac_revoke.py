"""Tests for RBAC role revocation and audit logging."""
import pytest
from apps.authorization.models import AuditLog, Role, UserRoleAssignment


@pytest.mark.django_db
def test_revoke_role_assignment_endpoint(api_client, super_admin, machine_operator, factory_a):
    api_client.force_authenticate(user=super_admin)
    assignment = UserRoleAssignment.objects.filter(user=machine_operator, is_active=True).first()
    res = api_client.post(f"/api/v1/rbac/assignments/{assignment.id}/revoke/")
    assert res.status_code == 200
    assignment.refresh_from_db()
    assert assignment.is_active is False
    assert AuditLog.objects.filter(action="role_revoked").exists()

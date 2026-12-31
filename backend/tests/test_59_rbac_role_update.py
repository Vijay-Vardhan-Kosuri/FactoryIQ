"""Tests for Role permission update endpoint by Super Admin."""
import pytest
from apps.authorization.models import Role


@pytest.mark.django_db
def test_super_admin_updates_role_permissions(api_client, super_admin):
    api_client.force_authenticate(user=super_admin)
    role = Role.objects.get(code=Role.DATA_ANALYST)
    res = api_client.patch(
        f"/api/v1/rbac/roles/{role.id}/",
        {"permission_codes": ["dashboard.view", "reports.view"]},
        format="json",
    )
    assert res.status_code == 200
    assert len(res.data["permissions"]) == 2

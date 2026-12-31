"""Tests for Role permission matrix completeness across all 7 roles."""
import pytest
from apps.authorization.models import Role


@pytest.mark.django_db
def test_all_seven_roles_seeded_with_permissions(seeded_rbac):
    expected_codes = {
        Role.SUPER_ADMIN,
        Role.FACTORY_MANAGER,
        Role.PRODUCTION_MANAGER,
        Role.MAINTENANCE_ENGINEER,
        Role.QUALITY_INSPECTOR,
        Role.MACHINE_OPERATOR,
        Role.DATA_ANALYST,
    }
    actual_codes = set(Role.objects.values_list("code", flat=True))
    assert expected_codes.issubset(actual_codes)
    for code in expected_codes:
        role = Role.objects.get(code=code)
        assert role.permissions.count() >= 5

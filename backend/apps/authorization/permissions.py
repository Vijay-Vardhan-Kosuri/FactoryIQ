"""RBAC permission enforcement and factory-level data isolation."""

from rest_framework.permissions import BasePermission


def user_has_role(user, role_code: str) -> bool:
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.role_assignments.filter(is_active=True, role__code=role_code).exists()


def user_permissions_set(user) -> set[str]:
    if not user or not user.is_authenticated:
        return set()
    if user.is_superuser or user_has_role(user, "super_admin"):
        return {"*"}
    perms = set()
    assignments = (
        user.role_assignments.select_related("role")
        .prefetch_related("role__permissions")
        .filter(is_active=True)
    )
    for assignment in assignments:
        for perm in assignment.role.permissions.all():
            perms.add(perm.code)
    return perms


def get_accessible_factory_ids(user) -> list | None:
    """Return None if user has global access across all factories, else list of factory UUIDs."""
    if not user or not user.is_authenticated:
        return []
    if user.is_superuser or user_has_role(user, "super_admin"):
        return None
    assignments = user.role_assignments.filter(is_active=True)
    if assignments.filter(factory__isnull=True).exists():
        # Global role (e.g. Data Analyst with no factory restriction)
        return None
    return list(
        assignments.filter(factory__isnull=False).values_list("factory_id", flat=True).distinct()
    )


class HasRBACPermission(BasePermission):
    """Enforce module-level RBAC permissions defined on the view."""

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_superuser or user_has_role(user, "super_admin"):
            return True

        required = None
        permission_map = getattr(view, "permission_map", None)
        if permission_map and getattr(view, "action", None) in permission_map:
            required = permission_map[view.action]
        elif hasattr(view, "required_permission"):
            required = view.required_permission

        if not required:
            return True

        user_perms = user_permissions_set(user)
        if "*" in user_perms:
            return True
        if isinstance(required, (list, tuple, set)):
            return any(r in user_perms for r in required)
        return required in user_perms


class FactoryScopeMixin:
    """Mixin for ViewSets to isolate data to the user's assigned factories."""

    factory_field = "factory_id"

    def filter_by_factory_scope(self, queryset):
        factory_ids = get_accessible_factory_ids(self.request.user)
        if factory_ids is None:
            return queryset
        if not factory_ids:
            return queryset.none()
        return queryset.filter(**{f"{self.factory_field}__in": factory_ids})

# [PR-023] Implement FactoryScopeMixin and RBAC permission checks

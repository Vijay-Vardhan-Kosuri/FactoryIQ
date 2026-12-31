"""URL routes for authorization and RBAC."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AuditLogViewSet,
    PermissionViewSet,
    RoleViewSet,
    SystemConfigurationViewSet,
    UserRoleAssignmentViewSet,
)

router = DefaultRouter()
router.register("permissions", PermissionViewSet, basename="permissions")
router.register("roles", RoleViewSet, basename="roles")
router.register("assignments", UserRoleAssignmentViewSet, basename="role-assignments")
router.register("audit-logs", AuditLogViewSet, basename="audit-logs")
router.register("settings", SystemConfigurationViewSet, basename="system-settings")

urlpatterns = [
    path("", include(router.urls)),
]

"""RBAC, AuditLog, and SystemConfiguration views."""

from django.contrib.auth import get_user_model
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import AuditLog, Permission, Role, SystemConfiguration, UserRoleAssignment
from .permissions import HasRBACPermission
from .serializers import (
    AuditLogSerializer,
    PermissionSerializer,
    RoleSerializer,
    SystemConfigurationSerializer,
    UserRoleAssignmentSerializer,
)
from .services import AuditService, RBACService

User = get_user_model()


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "rbac.manage"


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "rbac.manage"


class UserRoleAssignmentViewSet(viewsets.ModelViewSet):
    queryset = UserRoleAssignment.objects.select_related(
        "user", "role", "factory", "department"
    ).all()
    serializer_class = UserRoleAssignmentSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "rbac.manage"
    filterset_fields = ["user", "role", "factory", "is_active"]

    def create(self, request, *args, **kwargs):
        user_id = request.data.get("user")
        role_id = request.data.get("role")
        factory_id = request.data.get("factory") or None
        department_id = request.data.get("department") or None

        user = User.objects.get(pk=user_id)
        role = Role.objects.get(pk=role_id)
        from apps.factories.models import Department, Factory

        factory = Factory.objects.get(pk=factory_id) if factory_id else None
        department = Department.objects.get(pk=department_id) if department_id else None

        assignment = RBACService.assign_role(
            request.user, user, role, factory=factory, department=department
        )
        return Response(
            UserRoleAssignmentSerializer(assignment).data, status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=["post"])
    def revoke(self, request, pk=None):
        assignment = self.get_object()
        RBACService.revoke_role(request.user, assignment)
        return Response({"detail": "Role assignment revoked."})


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("actor").all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "audit.view"
    filterset_fields = ["module", "action", "actor"]
    search_fields = ["action", "module", "target_type", "target_id"]


class SystemConfigurationViewSet(viewsets.ModelViewSet):
    queryset = SystemConfiguration.objects.all()
    serializer_class = SystemConfigurationSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "settings.manage"

    def perform_create(self, serializer):
        obj = serializer.save(updated_by=self.request.user)
        AuditService.log(
            self.request.user,
            "config_created",
            "authorization",
            "SystemConfiguration",
            str(obj.id),
            {"key": obj.key},
        )

    def perform_update(self, serializer):
        obj = serializer.save(updated_by=self.request.user)
        AuditService.log(
            self.request.user,
            "config_updated",
            "authorization",
            "SystemConfiguration",
            str(obj.id),
            {"key": obj.key},
        )

# [PR-025] Expose RBAC role, assignment, and audit log endpoints

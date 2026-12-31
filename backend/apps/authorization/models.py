"""RBAC models: Permission, Role, UserRoleAssignment, AuditLog, SystemConfiguration."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Permission(TimeStampedModel):
    """Granular module-level permission."""

    code = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    module = models.CharField(max_length=80, db_index=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "authz_permissions"
        ordering = ["module", "code"]

    def __str__(self) -> str:
        return self.code


class Role(TimeStampedModel):
    """Manufacturing role with assigned permissions."""

    SUPER_ADMIN = "super_admin"
    FACTORY_MANAGER = "factory_manager"
    PRODUCTION_MANAGER = "production_manager"
    MAINTENANCE_ENGINEER = "maintenance_engineer"
    QUALITY_INSPECTOR = "quality_inspector"
    MACHINE_OPERATOR = "machine_operator"
    DATA_ANALYST = "data_analyst"

    code = models.CharField(max_length=64, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_system_role = models.BooleanField(default=True)
    permissions = models.ManyToManyField(Permission, related_name="roles", blank=True)

    class Meta:
        db_table = "authz_roles"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class UserRoleAssignment(TimeStampedModel):
    """Assigns a role to a user, optionally scoped to a factory and/or department."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="role_assignments"
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_assignments")
    factory = models.ForeignKey(
        "factories.Factory",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="role_assignments",
    )
    department = models.ForeignKey(
        "factories.Department",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="role_assignments",
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_roles",
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "authz_user_role_assignments"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "role", "factory", "department"],
                name="unique_user_role_factory_dept",
            )
        ]

    def __str__(self) -> str:
        scope = self.factory.code if self.factory else "GLOBAL"
        return f"{self.user.email} -> {self.role.code} [{scope}]"


class AuditLog(TimeStampedModel):
    """Immutable audit log for security, RBAC, and administrative actions."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=120, db_index=True)
    module = models.CharField(max_length=80, db_index=True)
    target_type = models.CharField(max_length=80, blank=True)
    target_id = models.CharField(max_length=80, blank=True)
    details = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = "authz_audit_logs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["module", "action", "created_at"]),
        ]


class SystemConfiguration(TimeStampedModel):
    """Platform-wide configurable settings managed by Super Admin."""

    key = models.CharField(max_length=120, unique=True, db_index=True)
    value = models.JSONField(default=dict)
    description = models.TextField(blank=True)
    is_sensitive = models.BooleanField(default=False)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = "authz_system_configurations"
        ordering = ["key"]

# [PR-021] Model Role, Permission, UserRoleAssignment, AuditLog, and SystemConfiguration

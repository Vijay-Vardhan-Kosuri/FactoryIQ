"""Serializers for RBAC, AuditLogs, and SystemConfiguration."""

from rest_framework import serializers

from .models import AuditLog, Permission, Role, SystemConfiguration, UserRoleAssignment


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_codes = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )

    class Meta:
        model = Role
        fields = [
            "id",
            "code",
            "name",
            "description",
            "is_system_role",
            "permissions",
            "permission_codes",
        ]

    def update(self, instance, validated_data):
        codes = validated_data.pop("permission_codes", None)
        role = super().update(instance, validated_data)
        if codes is not None:
            perms = Permission.objects.filter(code__in=codes)
            role.permissions.set(perms)
        return role


class UserRoleAssignmentSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source="user.email", read_only=True)
    role_code = serializers.CharField(source="role.code", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)
    factory_name = serializers.CharField(source="factory.name", read_only=True, default=None)

    class Meta:
        model = UserRoleAssignment
        fields = [
            "id",
            "user",
            "user_email",
            "role",
            "role_code",
            "role_name",
            "factory",
            "factory_name",
            "department",
            "is_active",
            "created_at",
        ]


class AuditLogSerializer(serializers.ModelSerializer):
    actor_email = serializers.CharField(source="actor.email", read_only=True, default=None)

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_email",
            "action",
            "module",
            "target_type",
            "target_id",
            "details",
            "ip_address",
            "created_at",
        ]


class SystemConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemConfiguration
        fields = ["id", "key", "value", "description", "is_sensitive", "updated_at"]

# [PR-024] Serialize roles, permissions, and scoped role assignments

"""Serializers for accounts and authentication."""

from rest_framework import serializers

from .models import LoginHistory, User, UserActivity


class UserSerializer(serializers.ModelSerializer):
    """Public/authenticated representation of a User with RBAC roles and permissions."""

    full_name = serializers.ReadOnlyField()
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    assigned_factory_ids = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "full_name",
            "employee_id",
            "phone",
            "job_title",
            "department_name",
            "is_active",
            "is_staff",
            "is_superuser",
            "is_verified",
            "last_login",
            "created_at",
            "roles",
            "permissions",
            "assigned_factory_ids",
        ]
        read_only_fields = ["id", "is_superuser", "last_login", "created_at"]

    def get_roles(self, obj: User) -> list[dict]:
        assignments = obj.role_assignments.select_related("role", "factory").filter(is_active=True)
        return [
            {
                "id": str(a.role.id),
                "code": a.role.code,
                "name": a.role.name,
                "factory_id": str(a.factory_id) if a.factory_id else None,
                "factory_name": a.factory.name if a.factory else None,
                "department_id": str(a.department_id) if a.department_id else None,
            }
            for a in assignments
        ]

    def get_permissions(self, obj: User) -> list[str]:
        if obj.is_superuser:
            return ["*"]
        perms = set()
        for a in (
            obj.role_assignments.select_related("role")
            .prefetch_related("role__permissions")
            .filter(is_active=True)
        ):
            for perm in a.role.permissions.all():
                perms.add(perm.code)
        return sorted(perms)

    def get_assigned_factory_ids(self, obj: User) -> list[str]:
        return [
            str(fid)
            for fid in obj.role_assignments.filter(is_active=True, factory_id__isnull=False)
            .values_list("factory_id", flat=True)
            .distinct()
        ]


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=100, required=False, default="")
    last_name = serializers.CharField(max_length=100, required=False, default="")
    employee_id = serializers.CharField(max_length=50, required=False, default="")
    phone = serializers.CharField(max_length=30, required=False, default="")
    job_title = serializers.CharField(max_length=120, required=False, default="")
    department_name = serializers.CharField(max_length=120, required=False, default="")


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=False, allow_blank=True)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.UUIDField()
    new_password = serializers.CharField(write_only=True, min_length=8)


class AdminUserCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=100, required=False, default="")
    last_name = serializers.CharField(max_length=100, required=False, default="")
    employee_id = serializers.CharField(max_length=50, required=False, default="")
    phone = serializers.CharField(max_length=30, required=False, default="")
    job_title = serializers.CharField(max_length=120, required=False, default="")
    department_name = serializers.CharField(max_length=120, required=False, default="")
    is_active = serializers.BooleanField(required=False, default=True)


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "employee_id",
            "phone",
            "job_title",
            "department_name",
            "is_active",
        ]


class LoginHistorySerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source="user.email", read_only=True, default=None)

    class Meta:
        model = LoginHistory
        fields = [
            "id",
            "user",
            "user_email",
            "email_attempted",
            "ip_address",
            "user_agent",
            "success",
            "failure_reason",
            "created_at",
        ]


class UserActivitySerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = UserActivity
        fields = [
            "id",
            "user",
            "user_email",
            "action",
            "module",
            "resource_type",
            "resource_id",
            "details",
            "ip_address",
            "created_at",
        ]

# [PR-012] Add registration and user profile serializers

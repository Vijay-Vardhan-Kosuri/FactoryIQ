"""RBAC and AuditLog service layer."""

from django.db import transaction

from apps.core.exceptions import ServiceError

from .models import AuditLog, Permission, Role, UserRoleAssignment

DEFAULT_PERMISSIONS = [
    ("users.manage", "Manage Users", "accounts"),
    ("rbac.manage", "Manage Roles & Permissions", "authorization"),
    ("settings.manage", "Manage System Settings", "authorization"),
    ("audit.view", "View Audit Logs", "authorization"),
    ("factories.view", "View Factories & Lines", "factories"),
    ("factories.manage", "Manage Factories & Lines", "factories"),
    ("production.view", "View Production Monitoring", "production"),
    ("production.manage", "Manage Production Orders & Targets", "production"),
    ("production.record", "Record Production Output", "production"),
    ("machines.view", "View Machines & Performance", "machines"),
    ("machines.manage", "Manage Machines", "machines"),
    ("sensors.view", "View Sensors & Telemetry", "sensors"),
    ("sensors.manage", "Manage Sensors & Simulators", "sensors"),
    ("predictive.view", "View Predictive Maintenance", "predictive_analytics"),
    ("predictive.train", "Train & Run ML Models", "predictive_analytics"),
    ("costs.view", "View Production Costs", "cost_analysis"),
    ("costs.manage", "Manage Production Costs", "cost_analysis"),
    ("quality.view", "View Quality & Defects", "quality"),
    ("quality.manage", "Manage Inspections & Defects", "quality"),
    ("downtime.view", "View Downtime Analytics", "downtime"),
    ("downtime.manage", "Manage Downtime & Predictions", "downtime"),
    ("maintenance.view", "View Maintenance Work Orders", "maintenance"),
    ("maintenance.manage", "Manage Maintenance Work Orders", "maintenance"),
    ("reports.view", "View & Export Reports", "reporting"),
    ("dashboard.view", "View Executive Dashboard", "reporting"),
]

ROLE_PERMISSION_MATRIX = {
    Role.SUPER_ADMIN: [p[0] for p in DEFAULT_PERMISSIONS],
    Role.FACTORY_MANAGER: [
        "dashboard.view",
        "factories.view",
        "factories.manage",
        "production.view",
        "machines.view",
        "sensors.view",
        "predictive.view",
        "costs.view",
        "costs.manage",
        "quality.view",
        "downtime.view",
        "maintenance.view",
        "reports.view",
    ],
    Role.PRODUCTION_MANAGER: [
        "dashboard.view",
        "factories.view",
        "production.view",
        "production.manage",
        "production.record",
        "machines.view",
        "sensors.view",
        "quality.view",
        "downtime.view",
        "reports.view",
    ],
    Role.MAINTENANCE_ENGINEER: [
        "dashboard.view",
        "factories.view",
        "machines.view",
        "machines.manage",
        "sensors.view",
        "sensors.manage",
        "predictive.view",
        "predictive.train",
        "downtime.view",
        "downtime.manage",
        "maintenance.view",
        "maintenance.manage",
        "reports.view",
    ],
    Role.QUALITY_INSPECTOR: [
        "dashboard.view",
        "factories.view",
        "production.view",
        "machines.view",
        "quality.view",
        "quality.manage",
        "reports.view",
    ],
    Role.MACHINE_OPERATOR: [
        "dashboard.view",
        "factories.view",
        "production.view",
        "production.record",
        "machines.view",
        "sensors.view",
        "maintenance.view",
        "downtime.view",
    ],
    Role.DATA_ANALYST: [
        "dashboard.view",
        "factories.view",
        "production.view",
        "machines.view",
        "sensors.view",
        "predictive.view",
        "costs.view",
        "quality.view",
        "downtime.view",
        "reports.view",
    ],
}

ROLE_DESCRIPTIONS = {
    Role.SUPER_ADMIN: (
        "Super Admin",
        "Complete platform access across all factories, users, and system settings.",
    ),
    Role.FACTORY_MANAGER: (
        "Factory Manager",
        "Manage assigned factories, monitor performance, costs, and approve reports.",
    ),
    Role.PRODUCTION_MANAGER: (
        "Production Manager",
        "Manage production schedules, orders, targets, and line efficiency.",
    ),
    Role.MAINTENANCE_ENGINEER: (
        "Maintenance Engineer",
        "Monitor machine health, predictive alerts, downtime, and work orders.",
    ),
    Role.QUALITY_INSPECTOR: (
        "Quality Inspector",
        "Manage product inspections, defect tracking, and quality approvals.",
    ),
    Role.MACHINE_OPERATOR: (
        "Machine Operator",
        "Monitor assigned lines/machines and record production output.",
    ),
    Role.DATA_ANALYST: (
        "Data Analyst",
        "Analyze operational trends, ML predictions, and export datasets.",
    ),
}


class AuditService:
    @staticmethod
    def log(
        actor,
        action: str,
        module: str,
        target_type: str = "",
        target_id: str = "",
        details: dict | None = None,
        ip_address: str | None = None,
    ):
        return AuditLog.objects.create(
            actor=actor,
            action=action,
            module=module,
            target_type=target_type,
            target_id=target_id,
            details=details or {},
            ip_address=ip_address,
        )


class RBACService:
    @staticmethod
    @transaction.atomic
    def seed_default_roles_and_permissions() -> None:
        perm_map = {}
        for code, name, module in DEFAULT_PERMISSIONS:
            perm, _ = Permission.objects.update_or_create(
                code=code, defaults={"name": name, "module": module}
            )
            perm_map[code] = perm

        for role_code, perm_codes in ROLE_PERMISSION_MATRIX.items():
            name, desc = ROLE_DESCRIPTIONS[role_code]
            role, _ = Role.objects.update_or_create(
                code=role_code,
                defaults={"name": name, "description": desc, "is_system_role": True},
            )
            role.permissions.set([perm_map[c] for c in perm_codes])

    @staticmethod
    @transaction.atomic
    def assign_role(actor, user, role: Role, factory=None, department=None) -> UserRoleAssignment:
        if not (
            actor.is_superuser
            or actor.role_assignments.filter(is_active=True, role__code=Role.SUPER_ADMIN).exists()
        ):
            raise ServiceError(
                "Only Super Admin can assign roles.", "privilege_escalation_blocked", 403
            )

        assignment, created = UserRoleAssignment.objects.update_or_create(
            user=user,
            role=role,
            factory=factory,
            department=department,
            defaults={"assigned_by": actor, "is_active": True},
        )
        AuditService.log(
            actor=actor,
            action="role_assigned",
            module="authorization",
            target_type="UserRoleAssignment",
            target_id=str(assignment.id),
            details={
                "target_user": user.email,
                "role": role.code,
                "factory": factory.code if factory else "GLOBAL",
            },
        )
        return assignment

    @staticmethod
    @transaction.atomic
    def revoke_role(actor, assignment: UserRoleAssignment) -> None:
        if not (
            actor.is_superuser
            or actor.role_assignments.filter(is_active=True, role__code=Role.SUPER_ADMIN).exists()
        ):
            raise ServiceError(
                "Only Super Admin can revoke roles.", "privilege_escalation_blocked", 403
            )
        assignment.is_active = False
        assignment.save(update_fields=["is_active", "updated_at"])
        AuditService.log(
            actor=actor,
            action="role_revoked",
            module="authorization",
            target_type="UserRoleAssignment",
            target_id=str(assignment.id),
            details={"target_user": assignment.user.email, "role": assignment.role.code},
        )

# [PR-022] Seed 7 enterprise roles and 25 module-level permissions

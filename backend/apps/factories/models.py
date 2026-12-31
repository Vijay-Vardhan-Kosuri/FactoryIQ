"""Factory, Department, ProductionLine, Shift, and Operator models."""

from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel, TimeStampedModel


class Factory(SoftDeleteModel):
    """Manufacturing plant or industrial facility."""

    code = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    location = models.CharField(max_length=200)
    country = models.CharField(max_length=100, default="United States")
    timezone_name = models.CharField(max_length=64, default="UTC")
    industry_type = models.CharField(max_length=100, default="Automotive & Precision Engineering")
    capacity_units_per_day = models.PositiveIntegerField(default=1000)
    is_active = models.BooleanField(default=True, db_index=True)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_factories",
    )

    class Meta:
        db_table = "factories_factories"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Department(SoftDeleteModel):
    """Operational department within a factory."""

    factory = models.ForeignKey(Factory, on_delete=models.CASCADE, related_name="departments")
    code = models.CharField(max_length=40)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    head = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="headed_departments",
    )

    class Meta:
        db_table = "factories_departments"
        ordering = ["factory", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["factory", "code"], name="unique_factory_department_code"
            )
        ]

    def __str__(self) -> str:
        return f"{self.factory.code}/{self.code} - {self.name}"


class ProductionLine(SoftDeleteModel):
    """Assembly or manufacturing production line."""

    STATUS_ACTIVE = "active"
    STATUS_IDLE = "idle"
    STATUS_MAINTENANCE = "maintenance"
    STATUS_OFFLINE = "offline"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_IDLE, "Idle"),
        (STATUS_MAINTENANCE, "Maintenance"),
        (STATUS_OFFLINE, "Offline"),
    ]

    factory = models.ForeignKey(Factory, on_delete=models.CASCADE, related_name="production_lines")
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="production_lines",
    )
    code = models.CharField(max_length=40)
    name = models.CharField(max_length=150)
    status = models.CharField(
        max_length=24, choices=STATUS_CHOICES, default=STATUS_ACTIVE, db_index=True
    )
    target_units_per_hour = models.PositiveIntegerField(default=50)
    supervisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="supervised_lines",
    )

    class Meta:
        db_table = "factories_production_lines"
        ordering = ["factory", "code"]
        constraints = [
            models.UniqueConstraint(fields=["factory", "code"], name="unique_factory_line_code")
        ]

    def __str__(self) -> str:
        return f"{self.factory.code}/{self.code} - {self.name}"


class Shift(TimeStampedModel):
    """Work shift schedule for a factory."""

    factory = models.ForeignKey(Factory, on_delete=models.CASCADE, related_name="shifts")
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=80)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "factories_shifts"
        ordering = ["factory", "start_time"]
        constraints = [
            models.UniqueConstraint(fields=["factory", "code"], name="unique_factory_shift_code")
        ]

    def __str__(self) -> str:
        return f"{self.factory.code} - {self.name}"


class Operator(SoftDeleteModel):
    """Machine operator assigned to a factory, line, and shift."""

    SKILL_JUNIOR = "junior"
    SKILL_MID = "mid"
    SKILL_SENIOR = "senior"
    SKILL_LEAD = "lead"
    SKILL_CHOICES = [
        (SKILL_JUNIOR, "Junior"),
        (SKILL_MID, "Intermediate"),
        (SKILL_SENIOR, "Senior"),
        (SKILL_LEAD, "Lead"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="operator_profile",
    )
    employee_code = models.CharField(max_length=40, unique=True, db_index=True)
    full_name = models.CharField(max_length=150)
    factory = models.ForeignKey(Factory, on_delete=models.CASCADE, related_name="operators")
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="operators"
    )
    assigned_line = models.ForeignKey(
        ProductionLine, on_delete=models.SET_NULL, null=True, blank=True, related_name="operators"
    )
    shift = models.ForeignKey(
        Shift, on_delete=models.SET_NULL, null=True, blank=True, related_name="operators"
    )
    skill_level = models.CharField(max_length=20, choices=SKILL_CHOICES, default=SKILL_MID)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "factories_operators"
        ordering = ["employee_code"]

    def __str__(self) -> str:
        return f"{self.employee_code} - {self.full_name}"

# [PR-029] Model Factory, Department, ProductionLine, Shift, and Operator

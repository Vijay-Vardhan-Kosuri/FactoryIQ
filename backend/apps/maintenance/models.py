"""MaintenanceRequest, MaintenanceWorkOrder, MaintenanceRecord, and FailureRecord models."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class MaintenanceRequest(TimeStampedModel):
    """Initial maintenance request submitted by operators or alerts."""

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]
    STATUS_CHOICES = [
        ("open", "Open"),
        ("converted", "Converted to Work Order"),
        ("rejected", "Rejected"),
    ]

    request_code = models.CharField(max_length=50, unique=True, db_index=True)
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="maintenance_requests"
    )
    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="maintenance_requests"
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    title = models.CharField(max_length=160)
    description = models.TextField()
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default="medium")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open", db_index=True)
    is_preventive = models.BooleanField(default=False)

    class Meta:
        db_table = "maintenance_requests"
        ordering = ["-created_at"]


class MaintenanceWorkOrder(TimeStampedModel):
    """Actionable maintenance work order with technician, parts, and lifecycle."""

    STATUS_OPEN = "open"
    STATUS_ASSIGNED = "assigned"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_ON_HOLD = "on_hold"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Open"),
        (STATUS_ASSIGNED, "Assigned"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_ON_HOLD, "On Hold"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]
    TYPE_CHOICES = [
        ("preventive", "Preventive"),
        ("corrective", "Corrective"),
        ("predictive", "Predictive"),
    ]
    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    work_order_number = models.CharField(max_length=50, unique=True, db_index=True)
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="work_orders"
    )
    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="work_orders"
    )
    request = models.ForeignKey(
        MaintenanceRequest,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="work_orders",
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_work_orders",
    )
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    maintenance_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="corrective")
    priority = models.CharField(
        max_length=20, choices=PRIORITY_CHOICES, default="medium", db_index=True
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_OPEN, db_index=True
    )
    scheduled_date = models.DateField(default=timezone.localdate)
    completed_at = models.DateTimeField(null=True, blank=True)
    spare_parts_used = models.JSONField(default=list, blank=True)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    actual_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    completion_notes = models.TextField(blank=True)

    class Meta:
        db_table = "maintenance_work_orders"
        ordering = ["-created_at"]


class MaintenanceRecord(TimeStampedModel):
    """Historical log of completed maintenance activities."""

    work_order = models.ForeignKey(
        MaintenanceWorkOrder,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="records",
    )
    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="maintenance_records"
    )
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="maintenance_records"
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    maintenance_type = models.CharField(max_length=20, default="preventive")
    performed_at = models.DateTimeField(default=timezone.now)
    duration_hours = models.FloatField(default=1.0)
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    summary = models.TextField()
    spare_parts = models.JSONField(default=list, blank=True)

    class Meta:
        db_table = "maintenance_records"
        ordering = ["-performed_at"]


class FailureRecord(TimeStampedModel):
    """Historical machine breakdown / failure log."""

    SEVERITY_CHOICES = [("minor", "Minor"), ("major", "Major"), ("critical", "Critical")]

    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="failure_records"
    )
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="failure_records"
    )
    failure_code = models.CharField(max_length=50, db_index=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="major")
    occurred_at = models.DateTimeField(default=timezone.now, db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    component = models.CharField(max_length=120)
    root_cause = models.TextField()
    repair_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        db_table = "maintenance_failure_records"
        ordering = ["-occurred_at"]

# [PR-071] Model MaintenanceRequest, WorkOrder, MaintenanceRecord, FailureRecord

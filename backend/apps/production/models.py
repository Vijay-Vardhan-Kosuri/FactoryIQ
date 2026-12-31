"""ProductionOrder, ProductionTarget, and ProductionRecord models."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel, TimeStampedModel


class ProductionOrder(SoftDeleteModel):
    """Manufacturing production order with target and completion tracking."""

    STATUS_SCHEDULED = "scheduled"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_PAUSED = "paused"
    STATUS_COMPLETED = "completed"
    STATUS_DELAYED = "delayed"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_SCHEDULED, "Scheduled"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_PAUSED, "Paused"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_DELAYED, "Delayed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("urgent", "Urgent"),
    ]

    order_number = models.CharField(max_length=50, unique=True, db_index=True)
    product_name = models.CharField(max_length=160)
    product_sku = models.CharField(max_length=80, db_index=True)
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="production_orders"
    )
    production_line = models.ForeignKey(
        "factories.ProductionLine", on_delete=models.CASCADE, related_name="production_orders"
    )
    target_quantity = models.PositiveIntegerField()
    produced_quantity = models.PositiveIntegerField(default=0)
    wip_inventory = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=24, choices=STATUS_CHOICES, default=STATUS_SCHEDULED, db_index=True
    )
    priority = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default="medium")
    scheduled_start = models.DateTimeField()
    scheduled_end = models.DateTimeField()
    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)
    assigned_operator = models.ForeignKey(
        "factories.Operator",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="production_orders",
    )
    is_bottleneck = models.BooleanField(default=False, db_index=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_orders",
    )

    class Meta:
        db_table = "production_orders"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["factory", "status"]),
            models.Index(fields=["production_line", "status"]),
        ]

    @property
    def completion_percentage(self) -> float:
        if self.target_quantity <= 0:
            return 0.0
        return round(min((self.produced_quantity / self.target_quantity) * 100.0, 100.0), 2)

    def __str__(self) -> str:
        return f"{self.order_number} ({self.product_name})"


class ProductionTarget(TimeStampedModel):
    """Daily shift-based production target per production line."""

    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="production_targets"
    )
    production_line = models.ForeignKey(
        "factories.ProductionLine", on_delete=models.CASCADE, related_name="production_targets"
    )
    target_date = models.DateField(db_index=True)
    shift = models.ForeignKey("factories.Shift", on_delete=models.SET_NULL, null=True, blank=True)
    target_units = models.PositiveIntegerField()
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "production_targets"
        ordering = ["-target_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["production_line", "target_date", "shift"],
                name="unique_line_date_shift_target",
            )
        ]


class ProductionRecord(TimeStampedModel):
    """Granular production output entry tied to an order and line."""

    production_order = models.ForeignKey(
        ProductionOrder, on_delete=models.CASCADE, related_name="records"
    )
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="production_records"
    )
    production_line = models.ForeignKey(
        "factories.ProductionLine", on_delete=models.CASCADE, related_name="production_records"
    )
    shift = models.ForeignKey("factories.Shift", on_delete=models.SET_NULL, null=True, blank=True)
    operator = models.ForeignKey(
        "factories.Operator", on_delete=models.SET_NULL, null=True, blank=True
    )
    quantity_produced = models.PositiveIntegerField()
    quantity_defective = models.PositiveIntegerField(default=0)
    wip_units = models.PositiveIntegerField(default=0)
    recorded_at = models.DateTimeField(default=timezone.now, db_index=True)
    is_simulated = models.BooleanField(default=False, db_index=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "production_records"
        ordering = ["-recorded_at"]
        indexes = [
            models.Index(fields=["factory", "recorded_at"]),
            models.Index(fields=["production_line", "recorded_at"]),
        ]

# [PR-033] Model ProductionOrder, ProductionTarget, and ProductionRecord

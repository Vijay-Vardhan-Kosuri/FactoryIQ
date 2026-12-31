"""Product, ProductInspection, DefectRecord, and QualityReport models."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel, TimeStampedModel


class Product(SoftDeleteModel):
    """Manufactured product catalog item."""

    sku = models.CharField(max_length=60, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    category = models.CharField(max_length=100, default="Precision Component")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    target_defect_rate_pct = models.FloatField(default=1.5)

    class Meta:
        db_table = "quality_products"
        ordering = ["sku"]

    def __str__(self) -> str:
        return f"{self.sku} - {self.name}"


class ProductInspection(TimeStampedModel):
    """Quality inspection record for a production batch or order."""

    APPROVAL_CHOICES = [
        ("pending", "Pending Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    inspection_code = models.CharField(max_length=50, unique=True, db_index=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="inspections")
    production_order = models.ForeignKey(
        "production.ProductionOrder",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inspections",
    )
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="inspections"
    )
    production_line = models.ForeignKey(
        "factories.ProductionLine",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inspections",
    )
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inspections",
    )
    inspected_units = models.PositiveIntegerField()
    accepted_units = models.PositiveIntegerField()
    rejected_units = models.PositiveIntegerField(default=0)
    rework_units = models.PositiveIntegerField(default=0)
    approval_status = models.CharField(
        max_length=20, choices=APPROVAL_CHOICES, default="pending", db_index=True
    )
    scheduled_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "quality_inspections"
        ordering = ["-scheduled_at"]

    @property
    def defect_rate_pct(self) -> float:
        if self.inspected_units <= 0:
            return 0.0
        return round((self.rejected_units / self.inspected_units) * 100.0, 2)

    @property
    def first_pass_yield_pct(self) -> float:
        if self.inspected_units <= 0:
            return 0.0
        first_pass = max(self.accepted_units - self.rework_units, 0)
        return round((first_pass / self.inspected_units) * 100.0, 2)


class DefectRecord(TimeStampedModel):
    """Categorized defect entry linked to an inspection."""

    CATEGORY_CHOICES = [
        ("dimensional", "Dimensional"),
        ("surface", "Surface"),
        ("material", "Material"),
        ("assembly", "Assembly"),
        ("electrical", "Electrical"),
        ("functional", "Functional"),
    ]
    SEVERITY_CHOICES = [("minor", "Minor"), ("major", "Major"), ("critical", "Critical")]

    inspection = models.ForeignKey(
        ProductInspection, on_delete=models.CASCADE, related_name="defects"
    )
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="defects"
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="defects")
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, db_index=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="minor")
    quantity = models.PositiveIntegerField(default=1)
    description = models.TextField()
    root_cause = models.TextField(blank=True)
    corrective_action = models.TextField(blank=True)

    class Meta:
        db_table = "quality_defect_records"
        ordering = ["-created_at"]


class QualityReport(TimeStampedModel):
    """Periodic quality summary snapshot."""

    title = models.CharField(max_length=160)
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.SET_NULL, null=True, blank=True
    )
    report_date = models.DateField(default=timezone.localdate)
    total_inspected = models.PositiveIntegerField(default=0)
    total_accepted = models.PositiveIntegerField(default=0)
    total_rejected = models.PositiveIntegerField(default=0)
    defect_rate_pct = models.FloatField(default=0.0)
    first_pass_yield_pct = models.FloatField(default=0.0)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    summary = models.TextField(blank=True)

    class Meta:
        db_table = "quality_reports"
        ordering = ["-report_date"]

# [PR-032] Define Product catalog and target defect rate model

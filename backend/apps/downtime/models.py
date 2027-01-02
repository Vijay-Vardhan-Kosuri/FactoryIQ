"""DowntimeRecord and DowntimePrediction models."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class DowntimeRecord(TimeStampedModel):
    """Tracks planned and unplanned equipment downtime."""

    TYPE_CHOICES = [
        ("planned", "Planned Downtime"),
        ("unplanned", "Unplanned Downtime"),
        ("breakdown", "Machine Breakdown"),
        ("maintenance", "Maintenance Downtime"),
    ]
    CAUSE_CHOICES = [
        ("mechanical", "Mechanical Failure"),
        ("electrical", "Electrical Fault"),
        ("thermal", "Thermal Overload"),
        ("material_shortage", "Material Shortage"),
        ("operator_error", "Operator Error"),
        ("software", "PLC / Software Fault"),
        ("scheduled_pm", "Scheduled Preventive Maintenance"),
    ]

    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="downtime_records"
    )
    production_line = models.ForeignKey(
        "factories.ProductionLine",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="downtime_records",
    )
    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="downtime_records"
    )
    downtime_type = models.CharField(
        max_length=24, choices=TYPE_CHOICES, default="unplanned", db_index=True
    )
    root_cause_category = models.CharField(
        max_length=32, choices=CAUSE_CHOICES, default="mechanical", db_index=True
    )
    start_time = models.DateTimeField(default=timezone.now, db_index=True)
    end_time = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.FloatField(default=0.0)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    root_cause_notes = models.TextField(blank=True)
    corrective_action = models.TextField(blank=True)
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = "downtime_records"
        ordering = ["-start_time"]

    def save(self, *args, **kwargs):
        if self.end_time and self.start_time and self.end_time >= self.start_time:
            self.duration_minutes = round(
                (self.end_time - self.start_time).total_seconds() / 60.0, 2
            )
        super().save(*args, **kwargs)


class DowntimePrediction(TimeStampedModel):
    """ML-estimated downtime probability and cost impact for a machine."""

    RISK_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="downtime_predictions"
    )
    downtime_probability = models.FloatField(
        help_text="0-100% estimated probability in next 7 days"
    )
    risk_level = models.CharField(max_length=20, choices=RISK_CHOICES, db_index=True)
    estimated_downtime_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    primary_risk_factor = models.CharField(max_length=120)
    recommended_action = models.TextField()
    is_simulated_data = models.BooleanField(default=True)
    predicted_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "downtime_predictions"
        ordering = ["-predicted_at"]

# [PR-076] Model DowntimeRecord with auto-duration and DowntimePrediction

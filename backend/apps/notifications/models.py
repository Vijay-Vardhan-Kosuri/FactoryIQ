"""Notification model and real-time alert broadcasting."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Notification(TimeStampedModel):
    """Operational alert or notification for users and factory teams."""

    SEVERITY_CHOICES = [("info", "Info"), ("warning", "Warning"), ("critical", "Critical")]
    CATEGORY_CHOICES = [
        ("sensor_alert", "Sensor Alert"),
        ("predictive_maintenance", "Predictive Maintenance"),
        ("quality", "Quality"),
        ("downtime", "Downtime"),
        ("maintenance", "Maintenance"),
        ("system", "System"),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )
    factory = models.ForeignKey(
        "factories.Factory",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    severity = models.CharField(
        max_length=20, choices=SEVERITY_CHOICES, default="info", db_index=True
    )
    category = models.CharField(
        max_length=40, choices=CATEGORY_CHOICES, default="system", db_index=True
    )
    is_read = models.BooleanField(default=False, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "notifications_notifications"
        ordering = ["-created_at"]

# [PR-101] Model Notification with severity, category, and factory scope

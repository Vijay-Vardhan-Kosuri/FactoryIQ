"""MLModelVersion and PredictiveMaintenanceResult models."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class MLModelVersion(TimeStampedModel):
    """Tracks trained ML model artifacts and evaluation metrics."""

    ALGO_CHOICES = [
        ("random_forest", "Random Forest"),
        ("xgboost", "XGBoost"),
        ("gradient_boosting", "Gradient Boosting"),
    ]
    TASK_CHOICES = [
        ("failure_prediction", "Equipment Failure Prediction"),
        ("rul_estimation", "Remaining Useful Life (RUL)"),
        ("downtime_risk", "Downtime Risk Estimation"),
    ]

    name = models.CharField(max_length=120)
    version = models.CharField(max_length=40, db_index=True)
    algorithm = models.CharField(max_length=40, choices=ALGO_CHOICES, default="xgboost")
    task_type = models.CharField(
        max_length=40, choices=TASK_CHOICES, default="failure_prediction", db_index=True
    )
    artifact_path = models.CharField(max_length=300)
    accuracy = models.FloatField(default=0.0)
    precision = models.FloatField(default=0.0)
    recall = models.FloatField(default=0.0)
    f1_score = models.FloatField(default=0.0)
    roc_auc = models.FloatField(default=0.0)
    rmse = models.FloatField(null=True, blank=True)
    training_samples = models.PositiveIntegerField(default=0)
    feature_columns = models.JSONField(default=list)
    is_active = models.BooleanField(default=True, db_index=True)
    trained_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "predictive_ml_model_versions"
        ordering = ["-created_at"]


class PredictiveMaintenanceResult(TimeStampedModel):
    """Stored ML prediction for a machine's failure risk and RUL."""

    RISK_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]
    PRIORITY_CHOICES = [
        ("routine", "Routine"),
        ("scheduled", "Scheduled"),
        ("urgent", "Urgent"),
        ("immediate", "Immediate"),
    ]

    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="predictions"
    )
    model_version = models.ForeignKey(
        MLModelVersion, on_delete=models.SET_NULL, null=True, blank=True, related_name="predictions"
    )
    health_score = models.FloatField(help_text="0-100 estimated machine health index")
    failure_probability = models.FloatField(help_text="0-100% estimated failure probability")
    risk_level = models.CharField(max_length=20, choices=RISK_CHOICES, db_index=True)
    estimated_rul_hours = models.FloatField(null=True, blank=True)
    confidence_score = models.FloatField(default=0.8)
    recommended_priority = models.CharField(
        max_length=20, choices=PRIORITY_CHOICES, default="routine"
    )
    recommendation_text = models.TextField()
    supporting_indicators = models.JSONField(default=dict)
    is_simulated_data = models.BooleanField(default=True)
    disclaimer = models.CharField(
        max_length=300,
        default="Probabilistic ML estimate based on telemetry trends; not a guaranteed failure forecast.",
    )
    predicted_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "predictive_maintenance_results"
        ordering = ["-predicted_at"]
        indexes = [
            models.Index(fields=["machine", "predicted_at"]),
            models.Index(fields=["risk_level", "predicted_at"]),
        ]

# [PR-062] Model MLModelVersion and PredictiveMaintenanceResult

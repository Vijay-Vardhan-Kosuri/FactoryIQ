"""Machine model for industrial equipment tracking."""

from django.db import models

from apps.core.models import SoftDeleteModel


class Machine(SoftDeleteModel):
    """Industrial machine assigned to a factory and production line."""

    STATUS_RUNNING = "running"
    STATUS_IDLE = "idle"
    STATUS_MAINTENANCE = "under_maintenance"
    STATUS_BREAKDOWN = "breakdown"
    STATUS_OFFLINE = "offline"
    STATUS_CHOICES = [
        (STATUS_RUNNING, "Running"),
        (STATUS_IDLE, "Idle"),
        (STATUS_MAINTENANCE, "Under Maintenance"),
        (STATUS_BREAKDOWN, "Breakdown"),
        (STATUS_OFFLINE, "Offline"),
    ]

    CATEGORY_CHOICES = [
        ("cnc_mill", "CNC Milling Center"),
        ("robotic_arm", "Robotic Welding Arm"),
        ("stamping_press", "Hydraulic Stamping Press"),
        ("injection_molder", "Injection Molding Machine"),
        ("assembly_station", "Automated Assembly Station"),
        ("packaging_unit", "High-Speed Packaging Unit"),
        ("conveyor", "Smart Conveyor System"),
        ("quality_scanner", "Optical Inspection Scanner"),
    ]

    machine_code = models.CharField(max_length=50, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    category = models.CharField(
        max_length=50, choices=CATEGORY_CHOICES, default="cnc_mill", db_index=True
    )
    manufacturer = models.CharField(max_length=120)
    model_number = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True)
    installation_date = models.DateField()
    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="machines"
    )
    production_line = models.ForeignKey(
        "factories.ProductionLine",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="machines",
    )
    status = models.CharField(
        max_length=30, choices=STATUS_CHOICES, default=STATUS_RUNNING, db_index=True
    )
    operating_hours = models.FloatField(default=0.0)
    rated_capacity_per_hour = models.PositiveIntegerField(default=60)
    ideal_cycle_time_sec = models.FloatField(default=60.0)
    temperature = models.FloatField(default=45.0, help_text="Latest temperature in Celsius")
    vibration = models.FloatField(default=1.2, help_text="Latest vibration RMS in mm/s")
    pressure = models.FloatField(default=6.5, help_text="Latest operating pressure in bar")
    energy_consumption_kwh = models.FloatField(default=0.0, help_text="Cumulative kWh")
    last_maintenance_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "machines_machines"
        ordering = ["machine_code"]
        indexes = [
            models.Index(fields=["factory", "status"]),
            models.Index(fields=["production_line", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.machine_code} - {self.name}"

# [PR-041] Model industrial Machine asset registry and telemetry snapshot

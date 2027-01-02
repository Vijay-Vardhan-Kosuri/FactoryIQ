"""ProductionCost and EnergyConsumption models."""

from django.db import models

from apps.core.models import TimeStampedModel


class ProductionCost(TimeStampedModel):
    """Tracks manufacturing expenses and estimated vs actual cost variance."""

    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="production_costs"
    )
    production_line = models.ForeignKey(
        "factories.ProductionLine",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="costs",
    )
    production_order = models.ForeignKey(
        "production.ProductionOrder",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="costs",
    )
    period_date = models.DateField(db_index=True)
    raw_material_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    labor_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    electricity_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    machine_operating_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    maintenance_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    overhead_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    estimated_total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    units_produced = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "cost_analysis_production_costs"
        ordering = ["-period_date"]
        indexes = [models.Index(fields=["factory", "period_date"])]

    @property
    def actual_total_cost(self) -> float:
        return round(
            float(self.raw_material_cost)
            + float(self.labor_cost)
            + float(self.electricity_cost)
            + float(self.machine_operating_cost)
            + float(self.maintenance_cost)
            + float(self.overhead_cost),
            2,
        )

    @property
    def cost_per_unit(self) -> float:
        if self.units_produced <= 0:
            return 0.0
        return round(self.actual_total_cost / self.units_produced, 2)

    @property
    def cost_variance(self) -> float:
        return round(self.actual_total_cost - float(self.estimated_total_cost), 2)


class EnergyConsumption(TimeStampedModel):
    """Daily machine energy consumption and electricity cost."""

    factory = models.ForeignKey(
        "factories.Factory", on_delete=models.CASCADE, related_name="energy_records"
    )
    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.CASCADE, related_name="energy_records"
    )
    recorded_date = models.DateField(db_index=True)
    kwh_consumed = models.FloatField(default=0.0)
    peak_demand_kw = models.FloatField(default=0.0)
    cost_per_kwh = models.FloatField(default=0.14)
    total_energy_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        db_table = "cost_analysis_energy_consumption"
        ordering = ["-recorded_date"]

    def save(self, *args, **kwargs):
        self.total_energy_cost = round(self.kwh_consumed * self.cost_per_kwh, 2)
        super().save(*args, **kwargs)

# [PR-091] Model ProductionCost and EnergyConsumption

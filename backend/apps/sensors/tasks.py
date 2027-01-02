"""Celery background tasks for IoT simulation and predictive maintenance."""

from celery import shared_task


@shared_task
def run_iot_sensor_simulation():
    from apps.sensors.services import SensorIngestionService

    readings = SensorIngestionService.simulate_batch()
    return {"simulated_readings": len(readings)}


@shared_task
def run_fleet_predictive_maintenance():
    from apps.machines.models import Machine
    from apps.predictive_analytics.ml_pipeline import PredictiveMaintenanceService

    count = 0
    for machine in Machine.objects.all():
        PredictiveMaintenanceService.predict_machine(machine)
        count += 1
    return {"predicted_machines": count}

# [PR-115] Run IoT simulation and fleet ML scoring via Celery tasks

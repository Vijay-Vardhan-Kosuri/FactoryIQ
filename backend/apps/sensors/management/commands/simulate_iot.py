"""Management command to run continuous or batch IoT sensor simulation."""

import time

from django.core.management.base import BaseCommand

from apps.sensors.services import SensorIngestionService


class Command(BaseCommand):
    help = "Simulates realistic industrial IoT sensor readings for development and demos."

    def add_arguments(self, parser):
        parser.add_argument(
            "--batches", type=int, default=1, help="Number of simulation batches (0 for infinite)"
        )
        parser.add_argument("--interval", type=float, default=5.0, help="Seconds between batches")

    def handle(self, *args, **options):
        batches = options["batches"]
        interval = options["interval"]
        iteration = 0
        while batches == 0 or iteration < batches:
            readings = SensorIngestionService.simulate_batch()
            iteration += 1
            self.stdout.write(f"[Batch {iteration}] Simulated {len(readings)} sensor readings.")
            if batches == 0 or iteration < batches:
                time.sleep(interval)

# [PR-055] Add CLI command for continuous simulated IoT telemetry

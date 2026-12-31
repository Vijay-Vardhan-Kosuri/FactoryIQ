"""Management command to subscribe to MQTT broker topics for industrial sensor ingestion."""

import logging

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.sensors.mqtt_client import handle_mqtt_message

logger = logging.getLogger("apps.sensors.mqtt")


class Command(BaseCommand):
    help = "Subscribes to the configured MQTT broker and ingests sensor telemetry."

    def handle(self, *args, **options):
        import paho.mqtt.client as mqtt

        topic = f"{settings.MQTT_TOPIC_PREFIX}/#"

        def on_connect(client, userdata, flags, reason_code, properties=None):
            self.stdout.write(
                f"Connected to MQTT broker {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}, subscribing to {topic}"
            )
            client.subscribe(topic)

        def on_message(client, userdata, msg):
            try:
                handle_mqtt_message(msg.payload)
            except Exception as exc:
                logger.error("Failed to process MQTT message on %s: %s", msg.topic, exc)

        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.on_connect = on_connect
        client.on_message = on_message
        client.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, 60)
        client.loop_forever()

# [PR-056] Add MQTT subscriber listener management command

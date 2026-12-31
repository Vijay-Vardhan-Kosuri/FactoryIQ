"""Tests for SensorConsumer WebSocket connection."""
import pytest
from channels.testing import WebsocketCommunicator
from apps.sensors.routing import SensorConsumer


@pytest.mark.asyncio
async def test_sensors_websocket_connect_disconnect():
    communicator = WebsocketCommunicator(SensorConsumer.as_asgi(), "/ws/sensors/")
    connected, _ = await communicator.connect()
    assert connected is True
    await communicator.disconnect()

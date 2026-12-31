"""Tests for WebSocket ProductionConsumer."""
import pytest
from channels.testing import WebsocketCommunicator
from apps.production.consumers import ProductionConsumer


@pytest.mark.asyncio
async def test_production_websocket_ping_pong():
    communicator = WebsocketCommunicator(ProductionConsumer.as_asgi(), "/ws/production/")
    connected, _ = await communicator.connect()
    assert connected is True
    await communicator.send_json_to({"type": "ping"})
    response = await communicator.receive_json_from()
    assert response == {"type": "pong"}
    await communicator.disconnect()

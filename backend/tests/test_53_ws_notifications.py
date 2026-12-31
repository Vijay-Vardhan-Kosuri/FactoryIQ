"""Tests for NotificationConsumer WebSocket connection."""
import pytest
from channels.testing import WebsocketCommunicator
from apps.notifications.consumers import NotificationConsumer


@pytest.mark.asyncio
async def test_notifications_websocket_connect_disconnect():
    communicator = WebsocketCommunicator(NotificationConsumer.as_asgi(), "/ws/notifications/")
    connected, _ = await communicator.connect()
    assert connected is True
    await communicator.disconnect()

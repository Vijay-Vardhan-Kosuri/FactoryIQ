"""WebSocket URL routing for production."""

from django.urls import re_path

from .consumers import ProductionConsumer

websocket_urlpatterns = [
    re_path(r"^ws/production/$", ProductionConsumer.as_asgi()),
]

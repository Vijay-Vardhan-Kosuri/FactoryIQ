"""ASGI config with HTTP and WebSocket routing."""

import os

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

django_asgi_app = get_asgi_application()

from apps.notifications.routing import websocket_urlpatterns as notification_ws  # noqa: E402
from apps.production.routing import websocket_urlpatterns as production_ws  # noqa: E402
from apps.sensors.routing import websocket_urlpatterns as sensor_ws  # noqa: E402

application = ProtocolTypeRouter(
    {
        "http": django_asgi_app,
        "websocket": AllowedHostsOriginValidator(
            URLRouter(production_ws + sensor_ws + notification_ws)
        ),
    }
)

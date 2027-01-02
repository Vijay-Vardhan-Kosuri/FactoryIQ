"""Structured request logging middleware."""

import logging
import time

logger = logging.getLogger("apps.requests")


class RequestLoggingMiddleware:
    """Log HTTP method, path, status, user, and elapsed milliseconds."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()
        response = self.get_response(request)
        duration_ms = round((time.monotonic() - start) * 1000, 2)
        user_id = getattr(getattr(request, "user", None), "id", None)
        logger.info(
            "method=%s path=%s status=%s duration_ms=%s user=%s",
            request.method,
            request.path,
            response.status_code,
            duration_ms,
            user_id,
        )
        return response

# [PR-114] Log structured request latency and user context

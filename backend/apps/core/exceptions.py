"""Centralized exception handling and domain exceptions."""

import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("apps.core")


class ServiceError(Exception):
    """Base domain service exception."""

    def __init__(self, message: str, code: str = "service_error", status_code: int = 400):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


def custom_exception_handler(exc, context):
    """Return consistent JSON error payloads across all API endpoints."""
    if isinstance(exc, ServiceError):
        return Response(
            {"error": {"code": exc.code, "message": exc.message}},
            status=exc.status_code,
        )

    if isinstance(exc, DjangoValidationError):
        return Response(
            {"error": {"code": "validation_error", "message": str(exc)}},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, IntegrityError):
        logger.warning("Database integrity error: %s", exc)
        return Response(
            {
                "error": {
                    "code": "integrity_error",
                    "message": "Operation violates a database uniqueness or foreign-key constraint.",
                }
            },
            status=status.HTTP_409_CONFLICT,
        )

    response = exception_handler(exc, context)
    if response is not None:
        detail = response.data
        return Response(
            {
                "error": {
                    "code": getattr(exc, "default_code", "api_error"),
                    "message": detail if isinstance(detail, str) else "Request failed.",
                    "details": detail,
                }
            },
            status=response.status_code,
        )

    logger.exception("Unhandled exception in API view: %s", exc)
    return Response(
        {"error": {"code": "internal_error", "message": "An unexpected internal error occurred."}},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )

# [PR-111] Centralize domain exceptions and structured error responses

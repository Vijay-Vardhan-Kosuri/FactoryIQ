"""Test settings for deterministic fast test execution."""

import os

from .base import *  # noqa: F403, F401

DEBUG = False
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

USE_POSTGRES_TEST = os.environ.get("USE_POSTGRES_TEST", "False").lower() in ("true", "1", "yes")

if USE_POSTGRES_TEST:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "manufacturing_test_db"),
            "USER": os.environ.get("POSTGRES_USER", "manufacturing_user"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "manufacturing_pass"),
            "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
    }
}

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

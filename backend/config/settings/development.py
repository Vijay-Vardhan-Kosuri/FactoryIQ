"""Development settings supporting PostgreSQL or SQLite fallback."""

import os

from .base import *  # noqa: F403, F401

DEBUG = True

USE_SQLITE = os.environ.get("USE_SQLITE", "True").lower() in ("true", "1", "yes")

if USE_SQLITE:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "manufacturing_db"),
            "USER": os.environ.get("POSTGRES_USER", "manufacturing_user"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "manufacturing_pass"),
            "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        }
    }

USE_REDIS_CHANNELS = os.environ.get("USE_REDIS_CHANNELS", "False").lower() in ("true", "1", "yes")

if USE_REDIS_CHANNELS:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels_redis.core.RedisChannelLayer",
            "CONFIG": {"hosts": [os.environ.get("REDIS_URL", "redis://localhost:6379/0")]},
        }
    }
else:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels.layers.InMemoryChannelLayer",
        }
    }

# [PR-004] Configure PostgreSQL and SQLite development fallback

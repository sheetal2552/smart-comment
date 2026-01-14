"""
Development settings for DRF project.
"""

import os
from .base import *

# Development-specific settings
DEBUG = True

# Cookie settings for development (HTTP allowed)
SESSION_COOKIE_SECURE = False  # Allow HTTP in development
CSRF_COOKIE_SECURE = False  # Allow HTTP in development
SECURE_SSL_REDIRECT = False  # No HTTPS redirect in development
SECURE_HSTS_SECONDS = 0  # Disable HSTS in development

# CORS - Allow credentials from frontend
CORS_ALLOW_CREDENTIALS = True

# Increase throttling rates for development (React StrictMode causes double-renders)
REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {
    "anon": "10000/hour",  # Very high limit for development
    "user": "10000/hour",
}

if DEBUG:
    try:
        import debug_toolbar
        INSTALLED_APPS += ["debug_toolbar"]
        MIDDLEWARE = ["debug_toolbar.middleware.DebugToolbarMiddleware"] + MIDDLEWARE

        # Debug toolbar settings
        INTERNAL_IPS = [
            "127.0.0.1",
        ]
    except ImportError:
        pass  # Debug toolbar not installed, skip

# Configure logging for development
LOGGING["handlers"]["console"]["level"] = "INFO"
LOGGING["loggers"]["django"]["level"] = "INFO"

# Add django.db.backends logger for database query logging
LOGGING["loggers"]["django.db.backends"] = {
    "handlers": ["console"],
    "level": "INFO",
    "propagate": False,
}

"""
Test settings for DRF project.
"""

from .base import *

# Test-specific settings
DEBUG = False

# Use file-based SQLite for tests (allows --reuse-db)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "test_db.sqlite3",
        "ATOMIC_REQUESTS": False,
    }
}

# Note: We keep migrations enabled for tests to ensure proper table creation
# This is slightly slower but more reliable
# MIGRATION_MODULES = DisableMigrations()  # Disabled to ensure tables are created properly

# Faster password hashing for tests
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

# Disable CSRF in tests
CSRF_COOKIE_SECURE = False
SESSION_COOKIE_SECURE = False

# Use console email backend for tests
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Disable throttling in tests
REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = []
REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {}

# Use simple cache backend
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    }
}

# Disable security features for tests
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0

# Logging - only errors in tests
LOGGING["handlers"]["console"]["level"] = "ERROR"
LOGGING["root"]["level"] = "ERROR"

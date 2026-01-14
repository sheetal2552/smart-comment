"""
Root conftest.py with global pytest fixtures.
"""

import os
import django
import pytest
from django.conf import settings
from rest_framework.test import APIClient

# Set Django settings module for tests
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings.test")
django.setup()


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    """
    Override the default database setup to ensure migrations are run.
    This fixture runs once per test session.
    """
    with django_db_blocker.unblock():
        # Import here to avoid early Django setup
        from django.core.management import call_command
        
        # Run migrations to create all tables
        call_command('migrate', '--noinput', verbosity=0)
        
        # Create cache table for tests
        call_command('createcachetable', verbosity=0)


@pytest.fixture
def api_client():
    """Return DRF API client."""
    return APIClient()


@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    """Give all tests access to the database."""
    pass

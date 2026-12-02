"""WSGI entry point for either site profile."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.website")
application = get_wsgi_application()

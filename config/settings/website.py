"""Settings for cihar.com and its localized hostnames."""

import os

from .base import *  # noqa: F403

CIHAR_SITE = "website"
ROOT_URLCONF = "website.urls"
ALLOWED_HOSTS = os.environ.get(
    "DJANGO_ALLOWED_HOSTS",
    "cihar.com cs.cihar.com xn--iha-eqa79a.com cs.xn--iha-eqa79a.com localhost 127.0.0.1",
).split()
MIDDLEWARE = [*MIDDLEWARE, "website.software.middleware.SiteLocaleMiddleware"]  # noqa: F405

TEMPLATES[0]["OPTIONS"]["context_processors"].append(  # noqa: F405
    "website.software.context_processors.translations"
)

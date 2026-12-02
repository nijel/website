"""Settings for blog.cihar.com."""

import os

from .base import *  # noqa: F403

CIHAR_SITE = "blog"
ROOT_URLCONF = "blog.urls"
ALLOWED_HOSTS = os.environ.get(
    "DJANGO_ALLOWED_HOSTS", "blog.cihar.com localhost 127.0.0.1"
).split()
CSRF_FAILURE_VIEW = "posts.views.csrf_failure"

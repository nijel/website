"""Settings shared by both site profiles."""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parents[2]
PRODUCTION = os.environ.get("DJANGO_PRODUCTION") == "1"
DEBUG = not PRODUCTION and os.environ.get("DJANGO_DEBUG") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if PRODUCTION:
        raise ImproperlyConfigured("Set DJANGO_SECRET_KEY in production.")
    SECRET_KEY = "local-development-key-for-cihar-websites-only"

CSRF_TRUSTED_ORIGINS = os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split()
CSRF_COOKIE_SECURE = PRODUCTION
SESSION_COOKIE_SECURE = PRODUCTION
SECURE_SSL_REDIRECT = PRODUCTION
SECURE_REDIRECT_EXEMPT = [r"^healthz$"]
if os.environ.get("DJANGO_TRUST_PROXY_HTTPS") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.sites",
    "django.contrib.sitemaps",
    "django.contrib.staticfiles",
    "taggit",
    "weblate_fonts",
    "posts",
    "blog",
    "website",
    "website.software",
    "common",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "common.context_processors.site_context",
            ],
        },
    },
]
WSGI_APPLICATION = "config.wsgi.application"

DATA_DIR = Path(os.environ.get("CIHAR_DATA_DIR", BASE_DIR / "var"))
database_engine = os.environ.get("CIHAR_DB_ENGINE", "sqlite3")
if PRODUCTION and database_engine != "postgresql":
    raise ImproperlyConfigured("Set CIHAR_DB_ENGINE=postgresql in production.")

if database_engine == "sqlite3":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": os.environ.get(
                "CIHAR_DB_NAME",
                Path(os.environ.get("CIHAR_DATA_DIR", BASE_DIR)) / "db.sqlite3",
            ),
        },
    }
elif database_engine == "postgresql":
    database_name = os.environ.get("CIHAR_DB_NAME", "")
    if PRODUCTION and not database_name.strip():
        raise ImproperlyConfigured("Set CIHAR_DB_NAME in production.")
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": database_name,
            **{
                key: os.environ.get(f"CIHAR_DB_{key}", "")
                for key in ("USER", "PASSWORD", "HOST", "PORT")
            },
        },
    }
else:
    raise ImproperlyConfigured(f"Unsupported CIHAR_DB_ENGINE: {database_engine}")

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Europe/Prague"
USE_TZ = True
LOCALE_PATHS = [BASE_DIR / "locale"]
SITE_ID = int(os.environ.get("DJANGO_SITE_ID", "1"))

STATIC_URL = "/static/"
STATIC_ROOT = Path(os.environ.get("CIHAR_STATIC_ROOT", BASE_DIR / "staticfiles"))
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage",
    },
}
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.environ.get("CIHAR_MEDIA_ROOT", DATA_DIR / "media"))
FILES_PATH = Path(os.environ.get("CIHAR_DOWNLOADS_ROOT", DATA_DIR / "downloads"))
BLOG_ORIGIN = os.environ.get("CIHAR_BLOG_ORIGIN", "https://blog.cihar.com").rstrip("/")
GRAVATAR_URL_PREFIX = "https://secure.gravatar.com/"

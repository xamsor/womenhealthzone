import os

from .base import *  # noqa: F401,F403

DEBUG = False

INSTALLED_APPS += ["django.contrib.postgres", "wagtailcache"]

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": BASE_DIR / "cache",
        "KEY_PREFIX": "wagtailcache",
        "TIMEOUT": 60 * 60 * 24,
    }
}

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "CHANGE-ME-IN-PRODUCTION")

ALLOWED_HOSTS = [
    "womenhealthzone.com",
    "www.womenhealthzone.com",
    "127.0.0.1",
    "localhost",
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "whz_cms"),
        "USER": os.environ.get("DB_USER", "whz"),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""),
        "HOST": os.environ.get("DB_HOST", "127.0.0.1"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}

STATIC_ROOT = BASE_DIR / "staticfiles"
STATIC_URL = "/static/"

# CompressedManifestStaticFilesStorage: content-hashed filenames + gzip/brotli pre-compression
STORAGES["staticfiles"]["BACKEND"] = "whitenoise.storage.CompressedManifestStaticFilesStorage"

MEDIA_ROOT = BASE_DIR / "media"
MEDIA_URL = "/media/"

CSRF_TRUSTED_ORIGINS = [
    "https://womenhealthzone.com",
    "https://www.womenhealthzone.com",
]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

WAGTAILADMIN_BASE_URL = "https://womenhealthzone.com"

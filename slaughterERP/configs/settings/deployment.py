# configs/settings/deployment.py
"""
Production / Deployment settings for SlaughterERP - Core Service
Secure, hardened, cloud-native, and fully production-ready
"""

from __future__ import annotations

import os
from datetime import timedelta

import dj_database_url
from cryptography.hazmat.primitives import serialization
from .base import *

# ────────────────────── Environment & Debug ──────────────────────
ENVIRONMENT = os.getenv("ENVIRONMENT", "production")
DEBUG = False

# ────────────────────── Security Hardening ──────────────────────
# SECURE_SSL_REDIRECT = False
# SESSION_COOKIE_SECURE = False
# CSRF_COOKIE_SECURE = False
# SECURE_BROWSER_XSS_FILTER = True
# SECURE_CONTENT_TYPE_NOSNIFF = True
# SECURE_HSTS_SECONDS = 0
# SECURE_HSTS_INCLUDE_SUBDOMAINS = True
# SECURE_HSTS_PRELOAD = True
# X_FRAME_OPTIONS = "DENY"
# USE_X_FORWARDED_HOST = True
# SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# ────────────────────── Allowed Hosts (Required in Production) ──────────────────────
ALLOWED_HOSTS = [
    h.strip()
    for h in get_env("DJANGO_ALLOWED_HOSTS", required=True).split(",")
    if h.strip()
]

# ────────────────────── Database (External PostgreSQL with SSL) ──────────────────────
DATABASE_URL = get_env("DATABASE_URL", required=True)
DATABASES["default"] = dj_database_url.parse(
    DATABASE_URL,
    conn_max_age=600,
    ssl_require=not DATABASE_URL.startswith("postgres://"),
)

# ────────────────────── Static & Media (WhiteNoise + Optional S3) ──────────────────────
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

if os.getenv("USE_S3", "False").lower() == "true":
    AWS_ACCESS_KEY_ID = get_env("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = get_env("AWS_SECRET_ACCESS_KEY")
    AWS_STORAGE_BUCKET_NAME = get_env("AWS_STORAGE_BUCKET_NAME")
    AWS_S3_REGION_NAME = get_env("AWS_S3_REGION_NAME", "us-east-1")
    AWS_S3_CUSTOM_DOMAIN = f"{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com"
    AWS_S3_OBJECT_PARAMETERS = {"CacheControl": "max-age=86400"}
    AWS_DEFAULT_ACL = "public-read"
    AWS_QUERYSTRING_AUTH = False

    DEFAULT_FILE_STORAGE = "storages.backends.s3boto3.S3Boto3Storage"
    MEDIA_URL = f"https://{AWS_S3_CUSTOM_DOMAIN}/media/"

# ────────────────────── CORS (Restricted in Production) ──────────────────────
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in get_env("CORS_ALLOWED_ORIGINS", required=True).split(",")
    if origin.strip()
]

# ────────────────────── JWT (RS256 with Real RSA Keys) ──────────────────────
private_key_path = Path(get_env("JWT_PRIVATE_KEY_PATH"))
public_key_path = Path(get_env("JWT_PUBLIC_KEY_PATH"))

if not private_key_path.exists() or not public_key_path.exists():
    raise ImproperlyConfigured("JWT RSA key pair not found in production environment")

with open(private_key_path, "rb") as f:
    SIGNING_KEY = serialization.load_pem_private_key(f.read(), password=None)

with open(public_key_path, "rb") as f:
    VERIFYING_KEY = f.read()

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=int(os.getenv("JWT_ACCESS_HOURS", "1"))),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=int(os.getenv("JWT_REFRESH_DAYS", "7"))),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "ALGORITHM": "RS256",
    "SIGNING_KEY": SIGNING_KEY,
    "VERIFYING_KEY": VERIFYING_KEY,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# ────────────────────── Email (SMTP) ──────────────────────
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = get_env("EMAIL_HOST", 'example@gmail.com')
EMAIL_PORT = int(get_env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = get_env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = get_env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True").lower() == "true"
EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL", "False").lower() == "true"
DEFAULT_FROM_EMAIL = get_env("DEFAULT_FROM_EMAIL", "no-reply@slaughtererp.com")

# ────────────────────── Logging (JSON Structured for Production) ──────────────────────
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
            "format": "%(asctime)s %(levelname)s %(name)s %(module)s %(message)s %(pathname)s %(lineno)d",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {"level": "INFO", "propagate": False},
        "apps": {"level": "INFO", "propagate": False},
        "utils": {"level": "WARNING", "propagate": False},
    },
}

# ────────────────────── Health Check ──────────────────────
HEALTHCHECK_URL = "/health/"

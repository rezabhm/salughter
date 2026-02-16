# configs/settings/dev.py
"""
Development-specific settings for SlaughterERP - Core Service
Secure, flexible, and developer-friendly configuration
"""

from __future__ import annotations

import os
from datetime import timedelta
from pathlib import Path

from .base import *

# ────────────────────── Debug & Hosts ──────────────────────
DEBUG = True
ALLOWED_HOSTS = ["*"]

# ────────────────────── Database ──────────────────────
DATABASES["default"] = {
    "ENGINE": os.getenv("DB_ENGINE", "django.db.backends.postgresql"),
    "NAME": os.getenv("DB_NAME", "slaughtererp"),
    "USER": os.getenv("DB_USER", "postgres"),
    "PASSWORD": os.getenv("DB_PASSWORD", "postgres1234"),
    "HOST": os.getenv("DB_HOST", "localhost"),
    "PORT": os.getenv("DB_PORT", "5432"),
    "CONN_MAX_AGE": 60,
}

# ────────────────────── CORS (Open in Development) ──────────────────────
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]

CORS_ALLOW_HEADERS = [
    "accept",
    "authorization",
    "content-type",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
]

CORS_ALLOW_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]

# ────────────────────── JWT Configuration (Flexible & Secure) ──────────────────────
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "RS256").upper()

# Paths to RSA keys (default locations)
private_key_path = Path(os.getenv("JWT_PRIVATE_KEY_PATH", "configs/settings/jwt/private_key.pem"))
public_key_path = Path(os.getenv("JWT_PUBLIC_KEY_PATH", "configs/settings/jwt/public_key.pem"))

# Load RSA keys if using RS256
if JWT_ALGORITHM == "RS256":
    try:
        with open(private_key_path, "rb") as f:
            SIGNING_KEY = f.read()
        with open(public_key_path, "rb") as f:
            VERIFYING_KEY = f.read()
    except FileNotFoundError as e:
        print(f"Warning: RSA key not found ({e.filename}), falling back to HS256")
        JWT_ALGORITHM = "HS256"
        SIGNING_KEY = SECRET_KEY
        VERIFYING_KEY = None
else:
    # HS256 fallback (common in dev)
    SIGNING_KEY = SECRET_KEY
    VERIFYING_KEY = None

# Simple JWT configuration
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=int(os.getenv("JWT_ACCESS_DAYS", "30"))),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=int(os.getenv("JWT_REFRESH_DAYS", "5"))),
    "ROTATE_REFRESH_TOKENS": os.getenv("JWT_ROTATE_REFRESH_TOKENS", "False").lower() == "true",
    "BLACKLIST_AFTER_ROTATION": os.getenv("JWT_BLACKLIST_AFTER_ROTATION", "True").lower() == "true",
    "ALGORITHM": JWT_ALGORITHM,
    "SIGNING_KEY": SIGNING_KEY,
    "VERIFYING_KEY": VERIFYING_KEY,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# ────────────────────── Email (Console in Development) ──────────────────────
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# ────────────────────── Logging (Verbose in Development) ──────────────────────
LOGGING["root"]["level"] = "DEBUG"
LOGGING["loggers"] = {
    "django": {"level": "INFO", "handlers": ["console"], "propagate": False},
    "apps": {"level": "DEBUG", "handlers": ["console"], "propagate": False},
    "utils": {"level": "DEBUG", "handlers": ["console"], "propagate": False},
}
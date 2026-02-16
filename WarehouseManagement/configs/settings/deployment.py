"""
Production settings = base settings + secure overrides.
"""

from configs.settings.base import *
import dj_database_url
from datetime import timedelta
from pathlib import Path
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Production overrides
DEBUG = False
ALLOWED_HOSTS = [h.strip() for h in env("DJANGO_ALLOWED_HOSTS", "*").split(",")]

# Security
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Database override
DATABASES["default"] = dj_database_url.parse(
    env("DATABASE_URL"),
    conn_max_age=int(env("DB_CONN_MAX_AGE", "600")),
)

# Static optimized
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# JWT (RS256)
jwt_pub_path = BASE_DIR / env("JWT_PUBLIC_KEY_PATH", "configs/settings/jwt/public_key.pem")
jwt_priv_path = BASE_DIR / env("JWT_PRIVATE_KEY_PATH", "configs/settings/jwt/private_key.pem")

VERIFYING_KEY = jwt_pub_path.read_bytes() if jwt_pub_path.exists() else None
SIGNING_KEY = jwt_priv_path.read_bytes() if jwt_priv_path.exists() else None

SIMPLE_JWT = {
    "ALGORITHM": "RS256",
    "VERIFYING_KEY": VERIFYING_KEY,
    "SIGNING_KEY": SIGNING_KEY,
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=int(env("JWT_ACCESS_HOURS", "1"))),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=int(env("JWT_REFRESH_DAYS", "5"))),
    "ROTATE_REFRESH_TOKENS": env("JWT_ROTATE_REFRESH_TOKENS", "False").lower() in ("true", "1", "yes"),
    "BLACKLIST_AFTER_ROTATION": env("JWT_BLACKLIST_AFTER_ROTATION", "True").lower() in ("true", "1", "yes"),
}

# Sentry
if env("SENTRY_DSN"):
    sentry_sdk.init(
        dsn=env("SENTRY_DSN"),
        integrations=[DjangoIntegration()],
        traces_sample_rate=float(env("SENTRY_TRACES_SAMPLE_RATE", "0.1")),
        send_default_pii=True,
    )

# Mongo / Celery / Caches / Logging server
MONGODB_URI = env("MONGODB_URI", "mongodb://mongo:27017/SlaughterERP_WarehouseManagement")
MONGODB_SETTINGS = {"db": env("MONGODB_DB", "SlaughterERP_WarehouseManagement"), "host": MONGODB_URI}

# Email
EMAIL_BACKEND = env("EMAIL_BACKEND", "django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = env("EMAIL_HOST", "smtp.example.com")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env("EMAIL_USE_TLS", "True").lower() in ("true", "1", "yes")

# Elasticsearch
ELASTICSEARCH_STATUS = env("ELASTICSEARCH_STATUS", "True").lower() in ("true", "1", "yes")

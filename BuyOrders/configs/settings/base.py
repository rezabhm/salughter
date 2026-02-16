"""
Base Django settings for SlaughterERP - BuyOrders Service.

This file contains shared configuration for all environments (dev/staging/prod).
It intentionally reads minimal environment here — env-specific files should
load .env and call env(...) to override values as needed.
"""

from __future__ import annotations
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Simple env helper for base-level defaults (non-raising)
def env(key: str, default: Optional[str] = None, cast: Any = None) -> Optional[Any]:
    """Return environment value or default. Optionally cast to a type."""
    val = os.getenv(key, default)
    if val is None:
        return None
    if cast:
        try:
            return cast(val)
        except Exception:
            return default
    return val

# ------------------------------------------------------------------------------
# Core / Security
# ------------------------------------------------------------------------------
SECRET_KEY: str = env("DJANGO_SECRET_KEY", "django-insecure-default-for-local-only")
ALLOWED_HOSTS: List[str] = [h.strip() for h in env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]").split(",") if h.strip()]

# ------------------------------------------------------------------------------
# Applications & Middleware
# ------------------------------------------------------------------------------
INSTALLED_APPS: List[str] = [
    # local apps
    "apps.core",
    "apps.buy",
    "apps.orders",

    # Django
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-party
    "corsheaders",
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "drf_yasg",
    "django_filters",
    "graphene_django",
    "django_prometheus",
]

MIDDLEWARE: List[str] = [
    "django_prometheus.middleware.PrometheusBeforeMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_prometheus.middleware.PrometheusAfterMiddleware",
]

ROOT_URLCONF = "configs.urls"
WSGI_APPLICATION = "configs.wsgi.application"

# ------------------------------------------------------------------------------
# Templates
# ------------------------------------------------------------------------------
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(BASE_DIR, "templates")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# ------------------------------------------------------------------------------
# Default DB (sqlite fallback - overridden by env-specific files)
# ------------------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": env("DB_ENGINE", "django.db.backends.sqlite3"),
        "NAME": env("DB_NAME", BASE_DIR / "db.sqlite3"),
    }
}

# ------------------------------------------------------------------------------
# Auth & Password Validation
# ------------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ------------------------------------------------------------------------------
# Internationalization
# ------------------------------------------------------------------------------
LANGUAGE_CODE = env("LANGUAGE_CODE", "fa-ir")
TIME_ZONE = env("TIME_ZONE", "Asia/Tehran")
USE_I18N = True
USE_TZ = True

# ------------------------------------------------------------------------------
# Static & Media
# ------------------------------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "configs" / "static"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "configs" / "media"

STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# ------------------------------------------------------------------------------
# REST Framework defaults
# ------------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ("rest_framework_simplejwt.authentication.JWTAuthentication",),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": int(env("PAGE_SIZE", "50")),
}

# ------------------------------------------------------------------------------
# Caching / Redis
# ------------------------------------------------------------------------------
REDIS_URL = env("REDIS_URL", "redis://redis:6379/1")
CACHES = {
    "default": {
        "BACKEND": env("DJANGO_CACHE_BACKEND", "django_redis.cache.RedisCache"),
        "LOCATION": REDIS_URL,
        "OPTIONS": {"CLIENT_CLASS": env("DJANGO_REDIS_CLIENT_CLASS", "django_redis.client.DefaultClient")},
    }
}

# ------------------------------------------------------------------------------
# Celery (basic settings)
# ------------------------------------------------------------------------------
CELERY_BROKER_URL = env("CELERY_BROKER_URL", env("AMQP_URL", "amqp://guest:guest@rabbitmq:5672//"))
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", REDIS_URL)
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_USE = env("CELERY_USE", "False").lower() in ("1", "true", "yes")

# ------------------------------------------------------------------------------
# MongoDB
# ------------------------------------------------------------------------------
MONGODB_URI = env("MONGODB_URI", "mongodb://mongo:27017/SlaughterERP_BuyOrders")
MONGODB_DB = env("MONGODB_DB", "SlaughterERP_BuyOrders")

# ------------------------------------------------------------------------------
# Elasticsearch (optional)
# ------------------------------------------------------------------------------
ELASTICSEARCH_STATUS = env("ELASTICSEARCH_STATUS", "False").lower() in ("1", "true", "yes")
ELASTICSEARCH_HOSTS = [h.strip() for h in env("ELASTICSEARCH_HOSTS", "http://elasticsearch:9200").split(",") if h.strip()]
ELASTICSEARCH_USER = env("ELASTICSEARCH_USER", "")
ELASTICSEARCH_PASSWORD = env("ELASTICSEARCH_PASSWORD", "")
ELASTICSEARCH_VERIFY = env("ELASTICSEARCH_INSECURE_SKIP_VERIFY", "True").lower() not in ("1", "true", "yes")

# ------------------------------------------------------------------------------
# Microservice URLs parsing (MICROSERVICE_URLS in .env expected as key=value,key2=value2,...)
# ------------------------------------------------------------------------------
raw_micro = env("MICROSERVICE_URLS", "")
MICROSERVICE_URLS: Dict[str, str] = {}
if raw_micro:
    for pair in raw_micro.split(","):
        if "=" in pair:
            k, v = pair.split("=", 1)
            MICROSERVICE_URLS[k.strip()] = v.strip()
# fallbacks / defaults
MICROSERVICE_URLS.setdefault("test_token", env("MICROSERVICE_TEST_TOKEN", "http://host.docker.internal:8000/api/v1/admin/accounts/role/"))
MICROSERVICE_URLS.setdefault("login", env("MICROSERVICE_LOGIN", "http://host.docker.internal:8000/api/v1/auth/login/"))

# ------------------------------------------------------------------------------
# Microservice credentials container
# ------------------------------------------------------------------------------
MICROSERVICE_CONFIGS = {}
raw_microcfg = env("MICROSERVICE_CONFIGS", "")
if raw_microcfg:
    for block in raw_microcfg.split(";"):
        if ":" in block:
            k, rest = block.split(":", 1)
            creds = {}
            for kv in rest.split(","):
                if "=" in kv:
                    kk, vv = kv.split("=", 1)
                    creds[kk.strip()] = vv.strip()
            MICROSERVICE_CONFIGS[k.strip()] = creds

# use the env-named username/password if present
MICROSERVICE_CONFIGS.setdefault(
    "SlaughterERP",
    {
        "username": env("MS_SLAUGHTERERP_USERNAME", env("MS_SLaughterERP_USERNAME", "service_buy_orders")),
        "password": env("MS_SLAUGHTERERP_PASSWORD", env("MS_SLaughterERP_PASSWORD", "12345")),
    },
)

# ------------------------------------------------------------------------------
# Email defaults (overridden in env-specific files)
# ------------------------------------------------------------------------------
EMAIL_BACKEND = env("EMAIL_BACKEND", "django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = env("EMAIL_HOST", "smtp.example.com")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env("EMAIL_USE_TLS", "True").lower() in ("1", "true", "yes")

# ------------------------------------------------------------------------------
# Logging server / centralized logging
# ------------------------------------------------------------------------------
LOG_SERVER_ENDPOINT = env("LOG_SERVER_ENDPOINT", "http://host.docker.internal:8010/api/v1/logs/c/")
STORE_LOGS = env("STORE_LOGS", "False").lower() in ("1", "true", "yes")

# ------------------------------------------------------------------------------
# Graphene
# ------------------------------------------------------------------------------
GRAPHENE = {"SCHEMA": env("GRAPHENE_SCHEMA", "GraphQL.schema.schema")}

# ------------------------------------------------------------------------------
# Default primary key
# ------------------------------------------------------------------------------
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

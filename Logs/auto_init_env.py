#!/usr/bin/env python3
"""
auto_init_env.py
Auto-generate a clean, secure and production-ready .env file
for the SlaughterERP - Logs Service (Docker Compose environment)

Features:
- Proper URL-encoding for PostgreSQL password
- Clean, well-structured output with sections and comments
- Uses correct Docker service names
- Fully idempotent – safe to run multiple times
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import quote_plus

# --------------------------------------------------------------------------- #
# Configuration (development defaults for Docker Compose)
# --------------------------------------------------------------------------- #

# Django core
ENVIRONMENT = "deployment"
DJANGO_DEBUG = "True"
DJANGO_ALLOWED_HOSTS = "*"
DJANGO_SECRET_KEY = "change-me-in-production-with-a-very-strong-50-char-secret!"
DJANGO_SETTINGS_MODULE = "configs.settings.deployment"

# PostgreSQL
POSTGRES_DB = "SlaughterERP_Logs"
POSTGRES_USER = "postgres"
POSTGRES_PASSWORD = "user1234"                      # Will be URL-encoded
POSTGRES_HOST = "postgres"                          # Docker service name
POSTGRES_PORT = "5432"

# Build safe DATABASE_URL
encoded_password = quote_plus(POSTGRES_PASSWORD)
DATABASE_URL = f"postgres://{POSTGRES_USER}:{encoded_password}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

# MongoDB
MONGODB_URI = "mongodb://mongodb:27017/SlaughterERP_Logs"
MONGODB_DB = "SlaughterERP_Logs"

# CORS (dev)
CORS_ALLOW_ALL_ORIGINS = "True"
CORS_ALLOWED_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"

# JWT (RS256)
JWT_ALGORITHM = "RS256"
JWT_PRIVATE_KEY_PATH = "configs/settings/jwt/private_key.pem"
JWT_PUBLIC_KEY_PATH = "configs/settings/jwt/public_key.pem"
JWT_ACCESS_HOURS = "1"
JWT_REFRESH_DAYS = "5"
JWT_ROTATE_REFRESH_TOKENS = "False"
JWT_BLACKLIST_AFTER_ROTATION = "True"

# Microservice credentials
MS_SLAUGHTERERP_USERNAME = "service_logs"
MS_SLAUGHTERERP_PASSWORD = "12345"

# Redis & Celery
REDIS_URL = "redis://redis:6379/2"
CELERY_BROKER_URL = "amqp://guest:guest@rabbitmq:5672//"
CELERY_RESULT_BACKEND = REDIS_URL
CELERY_USE = "True"

# Elasticsearch (optional)
ELASTICSEARCH_STATUS = "False"
ELASTICSEARCH_HOSTS = "http://elasticsearch:9200"

# Logging
LOG_SERVER_ENDPOINT = "http://host.docker.internal:8010/api/v1/logs/c/"
STORE_LOGS = "True"

# Email (dev)
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Health check
HEALTHCHECK_URL = "/health/"

# --------------------------------------------------------------------------- #
# Build .env content
# --------------------------------------------------------------------------- #

env_content = f"""# ─────────────────────────────────────────────────────────────
# SlaughterERP - Logs Service
# Auto-generated .env for Docker Compose development environment
# ─────────────────────────────────────────────────────────────

# Django Core Settings
ENVIRONMENT={ENVIRONMENT}
DJANGO_DEBUG={DJANGO_DEBUG}
DJANGO_ALLOWED_HOSTS={DJANGO_ALLOWED_HOSTS}
DJANGO_SECRET_KEY={DJANGO_SECRET_KEY}
DJANGO_SETTINGS_MODULE={DJANGO_SETTINGS_MODULE}

# PostgreSQL Database
POSTGRES_DB={POSTGRES_DB}
POSTGRES_USER={POSTGRES_USER}
POSTGRES_PASSWORD={POSTGRES_PASSWORD}
POSTGRES_HOST={POSTGRES_HOST}
POSTGRES_PORT={POSTGRES_PORT}
DATABASE_URL={DATABASE_URL}

# MongoDB
MONGODB_URI={MONGODB_URI}
MONGODB_DB={MONGODB_DB}

# Redis
REDIS_URL={REDIS_URL}

# Celery & RabbitMQ
CELERY_BROKER_URL={CELERY_BROKER_URL}
CELERY_RESULT_BACKEND={CELERY_RESULT_BACKEND}
CELERY_USE={CELERY_USE}

# CORS
CORS_ALLOW_ALL_ORIGINS={CORS_ALLOW_ALL_ORIGINS}
CORS_ALLOWED_ORIGINS={CORS_ALLOWED_ORIGINS}

# JWT Authentication
JWT_ALGORITHM={JWT_ALGORITHM}
JWT_PRIVATE_KEY_PATH={JWT_PRIVATE_KEY_PATH}
JWT_PUBLIC_KEY_PATH={JWT_PUBLIC_KEY_PATH}
JWT_ACCESS_HOURS={JWT_ACCESS_HOURS}
JWT_REFRESH_DAYS={JWT_REFRESH_DAYS}
JWT_ROTATE_REFRESH_TOKENS={JWT_ROTATE_REFRESH_TOKENS}
JWT_BLACKLIST_AFTER_ROTATION={JWT_BLACKLIST_AFTER_ROTATION}

# Microservices
MS_SLAUGHTERERP_USERNAME={MS_SLAUGHTERERP_USERNAME}
MS_SLAUGHTERERP_PASSWORD={MS_SLAUGHTERERP_PASSWORD}

# Elasticsearch
ELASTICSEARCH_STATUS={ELASTICSEARCH_STATUS}
ELASTICSEARCH_HOSTS={ELASTICSEARCH_HOSTS}

# Centralized Logging
LOG_SERVER_ENDPOINT={LOG_SERVER_ENDPOINT}
STORE_LOGS={STORE_LOGS}

# Email (development)
EMAIL_BACKEND={EMAIL_BACKEND}

# Health Check
HEALTHCHECK_URL={HEALTHCHECK_URL}
"""

# --------------------------------------------------------------------------- #
# Write .env file
# --------------------------------------------------------------------------- #

env_path = Path(".env")

env_path.write_text(env_content.strip() + "\n", encoding="utf-8")

print("=" * 70)
print("auto_init_env.py: .env file successfully generated for Logs Service")
print(f"Location: {env_path.resolve()}")
print("All services use correct Docker Compose names.")
print("=" * 70)
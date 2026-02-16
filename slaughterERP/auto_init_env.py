#!/usr/bin/env python3
"""
auto_init_env.py
Automatically generates a clean, secure, and professional .env file
for the SlaughterERP project (main Django service) when running with Docker Compose.

Features:
- Uses correct Docker service names (postgres, redis, rabbitmq, mongo, elasticsearch)
- URL-encodes PostgreSQL password safely
- Structured sections with clear headers
- No external dependencies – pure Python stdlib
- Ready for development & easy transition to production
"""

from pathlib import Path
from urllib.parse import quote_plus

# --------------------------------------------------------------------------- #
# Configuration constants – sensible development defaults
# --------------------------------------------------------------------------- #

# Django Core
ENVIRONMENT = "deployment"
DJANGO_DEBUG = "True"
DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1,0.0.0.0,[::1],*"
DJANGO_SECRET_KEY = "da%r7ega1r_(+8k_@v*p71t&o^#&g$v#a_ueuhuh!dd3z3"
DJANGO_SETTINGS_MODULE = "configs.settings.deployment"

# PostgreSQL
POSTGRES_DB = "slaughtererp"
POSTGRES_USER = "postgres"
POSTGRES_PASSWORD = "user1234"                    # Will be URL-encoded
POSTGRES_HOST = "postgres"
POSTGRES_PORT = "5432"
DB_ENGINE = "django.db.backends.postgresql"

# Safe DATABASE_URL with properly encoded password
encoded_password = quote_plus(POSTGRES_PASSWORD)
DATABASE_URL = f"postgres://{POSTGRES_USER}:{encoded_password}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

# Redis
REDIS_URL = "redis://redis:6379/1"

# Celery & RabbitMQ
CELERY_BROKER_URL = "amqp://guest:guest@rabbitmq:5672//"
CELERY_RESULT_BACKEND = REDIS_URL
CELERY_USE = "True"

# MongoDB
MONGODB_URI = "mongodb://mongo:27017/slaughtererp"
MONGODB_DB = "slaughtererp"

# CORS
CORS_ALLOW_ALL_ORIGINS = "True"
CORS_ALLOWED_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001"

# JWT Authentication (RS256)
JWT_ALGORITHM = "RS256"
JWT_PRIVATE_KEY_PATH = "configs/settings/jwt/private_key.pem"
JWT_PUBLIC_KEY_PATH = "configs/settings/jwt/public_key.pem"
JWT_HS_SECRET = "replace-me-only-if-using-hs256-in-dev"
JWT_ACCESS_HOURS = "24"
JWT_REFRESH_DAYS = "30"
JWT_ROTATE_REFRESH_TOKENS = "False"
JWT_BLACKLIST_AFTER_ROTATION = "True"

# Microservice Authentication
MS_SLAUGHTERERP_USERNAME = "service_sale_orders"
MS_SLAUGHTERERP_PASSWORD = "your_strong_service_password_here"

# Elasticsearch
ELASTICSEARCH_HOSTS = "http://elasticsearch:9200"
ELASTICSEARCH_USER = "elastic"
ELASTICSEARCH_PASSWORD = "your_strong_elastic_password"
ELASTICSEARCH_INSECURE_SKIP_VERIFY = "True"
ELASTICSEARCH_STATUS = "True"

# Centralized Logging
LOG_SERVER_ENDPOINT = "http://host.docker.internal:8010/api/v1/logs/c/"
STORE_LOGS = "False"

# S3 / Object Storage (optional – disabled by default)
USE_S3 = "False"
AWS_ACCESS_KEY_ID = ""
AWS_SECRET_ACCESS_KEY = ""
AWS_STORAGE_BUCKET_NAME = ""
AWS_S3_REGION_NAME = ""
AWS_S3_ENDPOINT_URL = ""

# Email (development)
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Health Check
HEALTHCHECK_URL = "/health/"

# --------------------------------------------------------------------------- #
# Build final .env content (exact match with your desired format)
# --------------------------------------------------------------------------- #

env_lines = [
    "# .env",
    "# SlaughterERP - Development Environment",
    "# Clean, secure, professional & ready-to-use",
    "# ─────────────────────────────────────────────────────────────\n",
    "# ────────────────────── Core Django Settings ──────────────────────",
    f"ENVIRONMENT={ENVIRONMENT}",
    f"DJANGO_DEBUG={DJANGO_DEBUG}",
    f"DJANGO_ALLOWED_HOSTS={DJANGO_ALLOWED_HOSTS}",
    f"DJANGO_SECRET_KEY={DJANGO_SECRET_KEY}",
    f"DJANGO_SETTINGS_MODULE={DJANGO_SETTINGS_MODULE}",
    "",
    "# ────────────────────── PostgreSQL Database ──────────────────────",
    f"DB_ENGINE={DB_ENGINE}",
    f"POSTGRES_DB={POSTGRES_DB}",
    f"POSTGRES_USER={POSTGRES_USER}",
    f"POSTGRES_PASSWORD={POSTGRES_PASSWORD}",
    f"POSTGRES_HOST={POSTGRES_HOST}",
    f"POSTGRES_PORT={POSTGRES_PORT}",
    f"DATABASE_URL={DATABASE_URL}",
    "",
    "# ────────────────────── Redis (Cache / Celery) ────────────────────",
    f"REDIS_URL={REDIS_URL}",
    "",
    "# ────────────────────── Celery & RabbitMQ ─────────────────────────",
    f"CELERY_BROKER_URL={CELERY_BROKER_URL}",
    f"CELERY_RESULT_BACKEND={CELERY_RESULT_BACKEND}",
    f"CELERY_USE={CELERY_USE}",
    "",
    "# ────────────────────── MongoDB (NoSQL) ───────────────────────────",
    f"MONGODB_URI={MONGODB_URI}",
    f"MONGODB_DB={MONGODB_DB}",
    "",
    "# ────────────────────── CORS Configuration ───────────────────────",
    f"CORS_ALLOW_ALL_ORIGINS={CORS_ALLOW_ALL_ORIGINS}",
    f"CORS_ALLOWED_ORIGINS={CORS_ALLOWED_ORIGINS}",
    "",
    "# ────────────────────── JWT Authentication (RS256) ────────────────",
    f"JWT_ALGORITHM={JWT_ALGORITHM}",
    f"JWT_PRIVATE_KEY_PATH={JWT_PRIVATE_KEY_PATH}",
    f"JWT_PUBLIC_KEY_PATH={JWT_PUBLIC_KEY_PATH}",
    f"JWT_HS_SECRET={JWT_HS_SECRET}",
    f"JWT_ACCESS_HOURS={JWT_ACCESS_HOURS}",
    f"JWT_REFRESH_DAYS={JWT_REFRESH_DAYS}",
    f"JWT_ROTATE_REFRESH_TOKENS={JWT_ROTATE_REFRESH_TOKENS}",
    f"JWT_BLACKLIST_AFTER_ROTATION={JWT_BLACKLIST_AFTER_ROTATION}",
    "",
    "# ────────────────────── Microservice Authentication ───────────────",
    f"MS_SLAUGHTERERP_USERNAME={MS_SLAUGHTERERP_USERNAME}",
    f"MS_SLAUGHTERERP_PASSWORD={MS_SLAUGHTERERP_PASSWORD}",
    "",
    "# ────────────────────── Elasticsearch ─────────────────────────────",
    f"ELASTICSEARCH_HOSTS={ELASTICSEARCH_HOSTS}",
    f"ELASTICSEARCH_USER={ELASTICSEARCH_USER}",
    f"ELASTICSEARCH_PASSWORD={ELASTICSEARCH_PASSWORD}",
    f"ELASTICSEARCH_INSECURE_SKIP_VERIFY={ELASTICSEARCH_INSECURE_SKIP_VERIFY}",
    f"ELASTICSEARCH_STATUS={ELASTICSEARCH_STATUS}",
    "",
    "# ────────────────────── Centralized Logging ───────────────────────",
    f"LOG_SERVER_ENDPOINT={LOG_SERVER_ENDPOINT}",
    f"STORE_LOGS={STORE_LOGS}",
    "",
    "# ────────────────────── S3 / Object Storage (Optional) ───────────",
    f"USE_S3={USE_S3}",
    f"AWS_ACCESS_KEY_ID={AWS_ACCESS_KEY_ID}",
    f"AWS_SECRET_ACCESS_KEY={AWS_SECRET_ACCESS_KEY}",
    f"AWS_STORAGE_BUCKET_NAME={AWS_STORAGE_BUCKET_NAME}",
    f"AWS_S3_REGION_NAME={AWS_S3_REGION_NAME}",
    f"AWS_S3_ENDPOINT_URL={AWS_S3_ENDPOINT_URL}",
    "",
    "# ────────────────────── Email (Development Console) ───────────────",
    f"EMAIL_BACKEND={EMAIL_BACKEND}",
    "",
    "# ────────────────────── Health Check Endpoint ─────────────────────",
    f"HEALTHCHECK_URL={HEALTHCHECK_URL}",
]

# --------------------------------------------------------------------------- #
# Write .env file
# --------------------------------------------------------------------------- #

env_path = Path(".env")
env_path.write_text("\n".join(env_lines) + "\n", encoding="utf-8")

# Success message
print("=" * 70)
print("auto_init_env.py: .env file successfully generated!")
print(f"Location: {env_path.resolve()}")
print("All services use correct Docker Compose names. Ready to run!")
print("=" * 70)
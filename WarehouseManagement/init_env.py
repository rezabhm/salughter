#!/usr/bin/env python3
"""
auto_init_env.py
Interactive .env generator for SlaughterERP - WarehouseManagement Service
Professional, clean, secure, and developer-friendly
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from urllib.parse import quote_plus


def prompt_with_default(prompt: str, default: str) -> str:
    value = input(f"{prompt} [{default}]: ").strip()
    return value if value else default


def run_command(cmd: list[str], error_msg: str) -> None:
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"Warning: {error_msg}")


def generate_rsa_keys(private_path: Path, public_path: Path) -> None:
    print("Generating RSA 4096-bit key pair...")
    run_command(
        ["openssl", "genpkey", "-algorithm", "RSA", "-out", str(private_path), "-pkeyopt", "rsa_keygen_bits:4096"],
        "Failed to generate private key"
    )
    run_command(
        ["openssl", "rsa", "-pubout", "-in", str(private_path), "-out", str(public_path)],
        "Failed to extract public key"
    )
    print(f"RSA keys generated:\n  Private: {private_path}\n  Public:  {public_path}")


def main() -> None:
    env_path = Path(".env")
    print("=" * 70)
    print("SlaughterERP - WarehouseManagement Service")
    print("Interactive .env Configuration Generator")
    print("=" * 70)

    print("\nDjango Core Settings")
    ENVIRONMENT = prompt_with_default("Environment (dev/deployment)", "deployment")
    DJANGO_DEBUG = prompt_with_default("DJANGO_DEBUG (True/False)", "True" if ENVIRONMENT == "dev" else "False")
    DJANGO_ALLOWED_HOSTS = prompt_with_default("DJANGO_ALLOWED_HOSTS", "*")
    DJANGO_SECRET_KEY = prompt_with_default("DJANGO_SECRET_KEY", "change-me-in-production-very-secure")
    DJANGO_SETTINGS_MODULE = "configs.settings.deployment"

    print("\nPostgreSQL Configuration")
    POSTGRES_DB = prompt_with_default("POSTGRES_DB", "SlaughterERP_WarehouseManagement")
    POSTGRES_USER = prompt_with_default("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD = prompt_with_default("POSTGRES_PASSWORD", "user1234")
    POSTGRES_HOST = prompt_with_default("POSTGRES_HOST", "postgres")
    POSTGRES_PORT = prompt_with_default("POSTGRES_PORT", "5432")
    DB_ENGINE = "django.db.backends.postgresql"

    encoded_pw = quote_plus(POSTGRES_PASSWORD)
    DATABASE_URL = f"postgres://{POSTGRES_USER}:{encoded_pw}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

    print("\nRedis & Celery")
    REDIS_URL = prompt_with_default("REDIS_URL", "redis://redis:6379/1")

    print("\nMongoDB")
    MONGODB_URI = prompt_with_default("MONGODB_URI", "mongodb://mongo:27017/SlaughterERP_WarehouseManagement")
    MONGODB_DB = prompt_with_default("MONGODB_DB", "SlaughterERP_WarehouseManagement")

    print("\nCORS Settings")
    CORS_ALLOW_ALL_ORIGINS = prompt_with_default("CORS_ALLOW_ALL_ORIGINS", "True")
    CORS_ALLOWED_ORIGINS = prompt_with_default("CORS_ALLOWED_ORIGINS", "http://localhost:3000")

    print("\nJWT Authentication")
    JWT_ALGORITHM = prompt_with_default("JWT_ALGORITHM (RS256/HS256)", "RS256").upper()
    JWT_PRIVATE_KEY_PATH = prompt_with_default("JWT_PRIVATE_KEY_PATH", "configs/settings/jwt/private_key.pem")
    JWT_PUBLIC_KEY_PATH = prompt_with_default("JWT_PUBLIC_KEY_PATH", "configs/settings/jwt/public_key.pem")
    JWT_HS_SECRET = prompt_with_default("JWT_HS_SECRET", "change-me-with-strong-random-hs256-secret")

    if JWT_ALGORITHM == "RS256":
        key_dir = Path(JWT_PRIVATE_KEY_PATH).parent
        key_dir.mkdir(parents=True, exist_ok=True)
        if not Path(JWT_PRIVATE_KEY_PATH).exists():
            if prompt_with_default("Generate new RSA 4096 key pair now?", "y").lower().startswith("y"):
                generate_rsa_keys(Path(JWT_PRIVATE_KEY_PATH), Path(JWT_PUBLIC_KEY_PATH))

    print("\nExternal Microservices")
    default_urls = (
        "test_token=http://host.docker.internal:8000/api/v1/admin/accounts/role/,"
        "login=http://host.docker.internal:8000/api/v1/auth/login/,"
        "product=http://host.docker.internal:8000/api/v1/admin/product/product/,"
        "product_owner=http://host.docker.internal:8000/api/v1/admin/ownership/product-owner/,"
        "car=http://host.docker.internal:8000/api/v1/admin/transportation/car/,"
        "driver=http://host.docker.internal:8000/api/v1/admin/transportation/driver/,"
        "agriculture=http://host.docker.internal:8000/api/v1/admin/ownership/agriculture/,"
        "city=http://host.docker.internal:8000/api/v1/admin/ownership/city/"
    )
    MICROSERVICE_URLS = prompt_with_default("MICROSERVICE_URLS", default_urls)
    MS_SLAUGHTERERP_USERNAME = prompt_with_default("MS_SLAUGHTERERP_USERNAME", "service_warehouse_management")
    MS_SLAUGHTERERP_PASSWORD = prompt_with_default("MS_SLAUGHTERERP_PASSWORD", "12345")

    print("\nEmail Configuration")
    EMAIL_BACKEND = prompt_with_default("EMAIL_BACKEND", "django.core.mail.backends.smtp.EmailBackend")
    EMAIL_HOST = prompt_with_default("EMAIL_HOST", "smtp.example.com")
    EMAIL_PORT = prompt_with_default("EMAIL_PORT", "587")
    EMAIL_HOST_USER = prompt_with_default("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = prompt_with_default("EMAIL_HOST_PASSWORD", "")
    EMAIL_USE_TLS = prompt_with_default("EMAIL_USE_TLS", "True")

    print("\nSecurity Settings")
    SECURE_SSL_REDIRECT = prompt_with_default("SECURE_SSL_REDIRECT", "False")
    SESSION_COOKIE_SECURE = prompt_with_default("SESSION_COOKIE_SECURE", "False")
    CSRF_COOKIE_SECURE = prompt_with_default("CSRF_COOKIE_SECURE", "False")

    print("\nElasticsearch")
    ELASTICSEARCH_HOSTS = prompt_with_default("ELASTICSEARCH_HOSTS", "http://elasticsearch:9200")
    ELASTICSEARCH_USER = prompt_with_default("ELASTICSEARCH_USER", "elastic")
    ELASTICSEARCH_PASSWORD = prompt_with_default("ELASTICSEARCH_PASSWORD", "PaJ*8-X9YaOD+YyGcBRk")
    ELASTICSEARCH_INSECURE_SKIP_VERIFY = prompt_with_default("Skip SSL verify", "True")
    ELASTICSEARCH_STATUS = prompt_with_default("ELASTICSEARCH_STATUS", "True")

    print("\nCelery")
    CELERY_BROKER_URL = prompt_with_default("CELERY_BROKER_URL", "amqp://guest:guest@rabbitmq:5672//")
    CELERY_USE = prompt_with_default("Enable Celery", "True")

    LOG_SERVER_ENDPOINT = prompt_with_default("LOG_SERVER_ENDPOINT", "http://host.docker.internal:8010/api/v1/logs/c/")
    STORE_LOGS = prompt_with_default("STORE_LOGS", "False")
    USE_S3 = prompt_with_default("Use S3 storage", "False")
    HEALTHCHECK_URL = prompt_with_default("HEALTHCHECK_URL", "/health/")

    content = f"""# ─────────────────────────────────────────────────────────────
# SlaughterERP - WarehouseManagement Service
# Auto-generated .env file
# ─────────────────────────────────────────────────────────────

# Django Core
ENVIRONMENT={ENVIRONMENT}
DJANGO_DEBUG={DJANGO_DEBUG}
DJANGO_ALLOWED_HOSTS={DJANGO_ALLOWED_HOSTS}
DJANGO_SECRET_KEY={DJANGO_SECRET_KEY}
DJANGO_SETTINGS_MODULE={DJANGO_SETTINGS_MODULE}

# Database
DB_ENGINE={DB_ENGINE}
POSTGRES_DB={POSTGRES_DB}
POSTGRES_USER={POSTGRES_USER}
POSTGRES_PASSWORD={POSTGRES_PASSWORD}
POSTGRES_HOST={POSTGRES_HOST}
POSTGRES_PORT={POSTGRES_PORT}
DATABASE_URL={DATABASE_URL}

# Redis
REDIS_URL={REDIS_URL}

# MongoDB
MONGODB_URI={MONGODB_URI}
MONGODB_DB={MONGODB_DB}

# CORS
CORS_ALLOW_ALL_ORIGINS={CORS_ALLOW_ALL_ORIGINS}
CORS_ALLOWED_ORIGINS={CORS_ALLOWED_ORIGINS}

# JWT
JWT_ALGORITHM={JWT_ALGORITHM}
JWT_PRIVATE_KEY_PATH={JWT_PRIVATE_KEY_PATH}
JWT_PUBLIC_KEY_PATH={JWT_PUBLIC_KEY_PATH}
JWT_HS_SECRET={JWT_HS_SECRET}
JWT_ACCESS_HOURS=1
JWT_REFRESH_DAYS=5
JWT_ROTATE_REFRESH_TOKENS=False
JWT_BLACKLIST_AFTER_ROTATION=True

# Microservices
MICROSERVICE_URLS={MICROSERVICE_URLS}
MICROSERVICE_TEST_TOKEN={MICROSERVICE_URLS.split(',')[0].split('=')[1].rstrip('/') if MICROSERVICE_URLS else ''}
MS_SLAUGHTERERP_USERNAME={MS_SLAUGHTERERP_USERNAME}
MS_SLAUGHTERERP_PASSWORD={MS_SLAUGHTERERP_PASSWORD}

# Email
EMAIL_BACKEND={EMAIL_BACKEND}
EMAIL_HOST={EMAIL_HOST}
EMAIL_PORT={EMAIL_PORT}
EMAIL_HOST_USER={EMAIL_HOST_USER}
EMAIL_HOST_PASSWORD={EMAIL_HOST_PASSWORD}
EMAIL_USE_TLS={EMAIL_USE_TLS}

# Security
SECURE_SSL_REDIRECT={SECURE_SSL_REDIRECT}
SESSION_COOKIE_SECURE={SESSION_COOKIE_SECURE}
CSRF_COOKIE_SECURE={CSRF_COOKIE_SECURE}
X_FRAME_OPTIONS=DENY
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True

# Elasticsearch
ELASTICSEARCH_HOSTS={ELASTICSEARCH_HOSTS}
ELASTICSEARCH_USER={ELASTICSEARCH_USER}
ELASTICSEARCH_PASSWORD={ELASTICSEARCH_PASSWORD}
ELASTICSEARCH_INSECURE_SKIP_VERIFY={ELASTICSEARCH_INSECURE_SKIP_VERIFY}
ELASTICSEARCH_STATUS={ELASTICSEARCH_STATUS}

# Celery
CELERY_BROKER_URL={CELERY_BROKER_URL}
CELERY_RESULT_BACKEND={REDIS_URL}
CELERY_USE={CELERY_USE}

# Logging & Storage
LOG_SERVER_ENDPOINT={LOG_SERVER_ENDPOINT}
STORE_LOGS={STORE_LOGS}
USE_S3={USE_S3}
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_STORAGE_BUCKET_NAME=
AWS_S3_REGION_NAME=

# Health
HEALTHCHECK_URL={HEALTHCHECK_URL}
"""

    env_path.write_text(content.strip() + "\n", encoding="utf-8")
    print("\n.env file successfully created/updated!")
    print(f"Location: {env_path.resolve()}")
    print("=" * 70)


if __name__ == "__main__":
    main()
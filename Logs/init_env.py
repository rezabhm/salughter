#!/usr/bin/env python
"""
auto_init_env.py
Interactive .env generator for SlaughterERP - Logs Service
Prompts the user for values and falls back to safe defaults if Enter is pressed.
"""

import os
from pathlib import Path

# Project root and .env file path
BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

# Load existing .env if exists (to show current values)
existing_env = {}
if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            existing_env[key] = value


def ask(prompt: str, default: str) -> str:
    """Ask user for input with a default value shown in brackets."""
    current = existing_env.get(prompt.split("=")[0], default)
    value = input(f"{prompt} [{current}]: ").strip()
    return value if value else current


def generate_env():
    """Generate the final .env file interactively."""
    print("\nGenerating .env file for Logs Service...\n")

    lines = [
        "# ─────────────────────────────────────────────────────────────",
        "# SlaughterERP - Logs Service",
        "# Auto-generated .env for Docker Compose environment",
        "# ─────────────────────────────────────────────────────────────\n",
    ]

    # === Django Core Settings ===
    lines.append("# Django Core Settings")
    lines.append(f"ENVIRONMENT={ask('ENVIRONMENT', 'deployment')}")
    lines.append(f"DJANGO_DEBUG={ask('DJANGO_DEBUG', 'True')}")
    lines.append(f"DJANGO_ALLOWED_HOSTS={ask('DJANGO_ALLOWED_HOSTS', '*')}")
    lines.append(f"DJANGO_SECRET_KEY={ask('DJANGO_SECRET_KEY', 'change-me-in-production-with-a-very-strong-50-char-secret!')}")
    lines.append(f"DJANGO_SETTINGS_MODULE={ask('DJANGO_SETTINGS_MODULE', 'configs.settings.deployment')}")
    lines.append("")

    # === PostgreSQL ===
    lines.append("# PostgreSQL Database")
    lines.append(f"POSTGRES_DB={ask('POSTGRES_DB', 'SlaughterERP_Logs')}")
    lines.append(f"POSTGRES_USER={ask('POSTGRES_USER', 'postgres')}")
    lines.append(f"POSTGRES_PASSWORD={ask('POSTGRES_PASSWORD', 'user1290')}")
    lines.append(f"POSTGRES_HOST={ask('POSTGRES_HOST', 'postgres')}")
    lines.append(f"POSTGRES_PORT={ask('POSTGRES_PORT', '5432')}")
    lines.append(f"DATABASE_URL=postgres://postgres:user1290@postgres:5432/SlaughterERP_Logs")
    lines.append("")

    # === MongoDB ===
    lines.append("# MongoDB")
    lines.append(f"MONGODB_URI=mongodb://mongodb:27017/SlaughterERP_Logs")
    lines.append(f"MONGODB_DB={ask('MONGODB_DB', 'SlaughterERP_Logs')}")
    lines.append("")

    # === Redis ===
    lines.append("# Redis")
    lines.append(f"REDIS_URL=redis://redis:6379/2")
    lines.append("")

    # === Celery & RabbitMQ ===
    lines.append("# Celery & RabbitMQ")
    lines.append(f"CELERY_BROKER_URL=amqp://guest:guest@rabbitmq:5672//")
    lines.append(f"CELERY_RESULT_BACKEND=redis://redis:6379/2")
    lines.append(f"CELERY_USE={ask('CELERY_USE', 'True')}")
    lines.append("")

    # === CORS ===
    lines.append("# CORS")
    lines.append(f"CORS_ALLOW_ALL_ORIGINS={ask('CORS_ALLOW_ALL_ORIGINS', 'True')}")
    lines.append(f"CORS_ALLOWED_ORIGINS={ask('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000')}")
    lines.append("")

    # === JWT Authentication ===
    lines.append("# JWT Authentication")
    lines.append(f"JWT_ALGORITHM={ask('JWT_ALGORITHM', 'RS256')}")
    lines.append(f"JWT_PRIVATE_KEY_PATH={ask('JWT_PRIVATE_KEY_PATH', 'configs/settings/jwt/private_key.pem')}")
    lines.append(f"JWT_PUBLIC_KEY_PATH={ask('JWT_PUBLIC_KEY_PATH', 'configs/settings/jwt/public_key.pem')}")
    lines.append(f"JWT_ACCESS_HOURS={ask('JWT_ACCESS_HOURS', '1')}")
    lines.append(f"JWT_REFRESH_DAYS={ask('JWT_REFRESH_DAYS', '5')}")
    lines.append(f"JWT_ROTATE_REFRESH_TOKENS={ask('JWT_ROTATE_REFRESH_TOKENS', 'False')}")
    lines.append(f"JWT_BLACKLIST_AFTER_ROTATION={ask('JWT_BLACKLIST_AFTER_ROTATION', 'True')}")
    lines.append("")

    # === Microservices ===
    lines.append("# Microservices")
    lines.append(f"MS_SLAUGHTERERP_USERNAME={ask('MS_SLAUGHTERERP_USERNAME', 'service_logs')}")
    lines.append(f"MS_SLAUGHTERERP_PASSWORD={ask('MS_SLAUGHTERERP_PASSWORD', '12345')}")
    lines.append("")

    # === Elasticsearch ===
    lines.append("# Elasticsearch")
    lines.append(f"ELASTICSEARCH_STATUS={ask('ELASTICSEARCH_STATUS', 'False')}")
    lines.append(f"ELASTICSEARCH_HOSTS={ask('ELASTICSEARCH_HOSTS', 'http://elasticsearch:9200')}")
    lines.append("")

    # === Centralized Logging ===
    lines.append("# Centralized Logging")
    lines.append(f"LOG_SERVER_ENDPOINT={ask('LOG_SERVER_ENDPOINT', 'http://host.docker.internal:8010/api/v1/logs/c/')}")
    lines.append(f"STORE_LOGS={ask('STORE_LOGS', 'True')}")
    lines.append("")

    # === Email ===
    lines.append("# Email (development)")
    lines.append(f"EMAIL_BACKEND={ask('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')}")
    lines.append("")

    # === Health Check ===
    lines.append("# Health Check")
    lines.append(f"HEALTHCHECK_URL={ask('HEALTHCHECK_URL', '/health/')}")

    # Write to file
    content = "\n".join(lines) + "\n"
    ENV_FILE.write_text(content, encoding="utf-8")

    print("\n.env file successfully generated!")
    print(f"Location: {ENV_FILE}\n")
    print("All services use correct Docker Compose service names.\n")


if __name__ == "__main__":
    generate_env()
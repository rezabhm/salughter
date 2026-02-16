"""
Development environment settings
"""
from .base import *
from datetime import timedelta
import os

# Debug & hosts
DEBUG = os.getenv("DJANGO_DEBUG", "True") == "True"
ALLOWED_HOSTS = os.getenv("DJANGO_ALLOWED_HOSTS", "*").split(",")

# PostgreSQL (works both locally and in Docker dev)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("POSTGRES_DB", "SlaughterERP_Logs"),
        "USER": os.getenv("POSTGRES_USER", "postgres"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD", "rezabhm1290"),
        "HOST": os.getenv("POSTGRES_HOST", "localhost"),
        "PORT": os.getenv("POSTGRES_PORT", "5432"),
    }
}

# MongoDB
MONGODB_SETTINGS = {
    "db": os.getenv("MONGODB_DB", "SlaughterERP_Logs"),
    "host": os.getenv("MONGODB_URI", "mongodb://localhost:27017/SlaughterERP_Logs"),
}

# CORS
CORS_ALLOW_ALL_ORIGINS = os.getenv("CORS_ALLOW_ALL_ORIGINS", "True") == "True"
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]

# JWT – load public key
public_key_path = os.getenv("JWT_PUBLIC_KEY_PATH", "configs/settings/jwt/public_key.pem")
if os.path.exists(public_key_path):
    with open(public_key_path, "rb") as f:
        JWT_PUBLIC_KEY = f.read()
else:
    raise FileNotFoundError(f"JWT public key not found at {public_key_path}")

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=int(os.getenv("JWT_ACCESS_HOURS", "1"))),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=int(os.getenv("JWT_REFRESH_DAYS", "5"))),
    "ALGORITHM": os.getenv("JWT_ALGORITHM", "RS256"),
    "VERIFYING_KEY": JWT_PUBLIC_KEY,
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": True,
}

# Microservice authentication credentials
MICROSERVICE_CONFIGS = {
    "SlaughterERP": {
        "username": os.getenv("MS_SLAUGHTERERP_USERNAME", "service_logs"),
        "password": os.getenv("MS_SLAUGHTERERP_PASSWORD", "12345"),
    }
}

# Microservice endpoint URLs (your code expects this dict)
MICROSERVICE_URL = {
    # Uncomment and set in .env when needed
    # "test_token": "http://127.0.0.1:8000/api/v1/admin/accounts/role/",
    # "login": "http://127.0.0.1:8000/api/v1/auth/login",
    # "product": "http://127.0.0.1:8000/api/v1/admin/product/product/",
}
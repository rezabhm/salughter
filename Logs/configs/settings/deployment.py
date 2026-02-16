"""
Production / Docker deployment settings
All values come from environment variables – 12-factor compliant
"""
from .base import *
from datetime import timedelta
import os

# Security
DEBUG = False
ALLOWED_HOSTS = [h.strip() for h in os.getenv("DJANGO_ALLOWED_HOSTS", "*").split(",") if h.strip()]

# PostgreSQL
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["POSTGRES_DB"],
        "USER": os.environ["POSTGRES_USER"],
        "PASSWORD": os.environ["POSTGRES_PASSWORD"],
        "HOST": os.environ["POSTGRES_HOST"],
        "PORT": os.environ["POSTGRES_PORT"],
    }
}

# MongoDB
MONGODB_SETTINGS = {
    "db": os.environ["MONGODB_DB"],
    "host": os.environ["MONGODB_URI"],
}

# CORS
CORS_ALLOW_ALL_ORIGINS = os.getenv("CORS_ALLOW_ALL_ORIGINS", "False") == "True"
if not CORS_ALLOW_ALL_ORIGINS:
    CORS_ALLOWED_ORIGINS = [
        origin.strip()
        for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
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

# Microservice credentials
MICROSERVICE_CONFIGS = {
    "SlaughterERP": {
        "username": os.environ["MS_SLAUGHTERERP_USERNAME"],
        "password": os.environ["MS_SLAUGHTERERP_PASSWORD"],
    }
}

# Microservice URLs – your serializer uses this dict
MICROSERVICE_URL = {

    # 'test_token': 'http://127.0.0.1:8000/api/v1/admin/accounts/role/',
    # 'login': 'http://127.0.0.1:8000/api/v1/auth/login',
    #
    # 'product': 'http://127.0.0.1:8000/api/v1/admin/product/product/',
    # 'product_owner': 'http://127.0.0.1:8000/api/v1/admin/ownership/product-owner/',
    # 'car': 'http://127.0.0.1:8000/api/v1/admin/transportation/car/',
    # 'driver': 'http://127.0.0.1:8000/api/v1/admin/transportation/driver/',
    # 'agriculture': 'http://127.0.0.1:8000/api/v1/admin/ownership/agriculture/',
    # 'city': 'http://127.0.0.1:8000/api/v1/admin/ownership/city/',

}

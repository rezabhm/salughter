"""
Production settings = dev settings + secure overrides.
"""

# from configs.settings.dev import *
from configs.settings.base import *
import dj_database_url
from datetime import timedelta
from pathlib import Path
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# ــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــ
# Production overrides
# ــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــــ
DEBUG = False
ALLOWED_HOSTS = [h.strip() for h in env("DJANGO_ALLOWED_HOSTS", "*").split(",")]

# Security
# SECURE_SSL_REDIRECT = True            # use it when you use nginx for handle https
# SESSION_COOKIE_SECURE = True          # use it when you use nginx for handle https
# CSRF_COOKIE_SECURE = True              # use it when you use nginx for handle https
#
# SECURE_HSTS_SECONDS = 31536000          # use it when you use nginx for handle https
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

SIMPLE_JWT={
    "ALGORITHM": "RS256",
    "VERIFYING_KEY": VERIFYING_KEY,
    "SIGNING_KEY": SIGNING_KEY,
}

# Sentry
sentry_sdk.init(
    dsn=env("SENTRY_DSN"),
    integrations=[DjangoIntegration()],
    traces_sample_rate=float(env("SENTRY_TRACES_SAMPLE_RATE", "0.1")),
    send_default_pii=True,
)

# -------------------------
# Mongo / Celery / Caches / Logging server (respect env)
# -------------------------
MONGODB_URI = env("MONGODB_URI", "mongodb://mongo:27017/SlaughterERP_BuyOrders")
MONGODB_SETTINGS = {"db": env("MONGODB_DB", "SlaughterERP_BuyOrders"), "host": MONGODB_URI}

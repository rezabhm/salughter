# configs/settings/__init__.py
from .base import *

env = os.getenv("ENVIRONMENT", "development").lower()

if env in ("production", "prod", "deployment", "deploy"):
    from .deployment import *
else:
    from .development import *

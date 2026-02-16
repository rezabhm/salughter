# configs/settings/__init__.py
from .base import *

env = os.getenv("ENVIRONMENT", "dev")

if env in ["deployment", 'production', 'dep', 'deploy']:
    from .deployment import *
else:
    from .dev import *
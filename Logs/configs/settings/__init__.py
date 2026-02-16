"""
Automatically loads the correct settings module based on the ENVIRONMENT variable.
"""
import os

ENVIRONMENT = os.getenv("ENVIRONMENT", "development").lower()

if ENVIRONMENT == ["development", 'dev']:
    from .dev import *  # noqa: F401,F403
else:
    from .deployment import *  # noqa: F401,F403

# apps/buy/apps.py
from django.apps import AppConfig
from django.conf import settings
from mongoengine import connect
import threading
import time


class BuyConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.buy'

    def ready(self):
        mongo_setting = settings.MONGODB_SETTINGS
        connect(**mongo_setting)

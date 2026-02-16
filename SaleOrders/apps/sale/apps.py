# apps/sale/apps.py

from django.apps import AppConfig
from django.conf import settings
from mongoengine import connect


class SaleConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.sale'

    def ready(self):
        mongo_setting = settings.MONGODB_SETTINGS
        connect(**mongo_setting)

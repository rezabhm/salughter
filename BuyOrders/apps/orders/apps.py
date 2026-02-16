# apps/orders/apps.py
from django.apps import AppConfig
from django.conf import settings
from mongoengine import connect
import threading
import time

# ایمپورت فقط برای type hint و دسترسی در تابع
from apps.orders.elasticsearch.utils import (
    create_index_bank_account,
    create_index_seller,
    create_index_product_information,
    create_index_purchase_order,
    create_index_invoice,
    create_index_payment,
)


class OrdersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.orders'

    def ready(self):
        mongo_setting = settings.MONGODB_SETTINGS
        connect(**mongo_setting)

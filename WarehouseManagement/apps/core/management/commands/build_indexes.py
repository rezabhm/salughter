# apps/core/management/commands/init_elasticsearch_indexes.py
"""
Professional management command to initialize all Elasticsearch indexes
for the SlaughterERP - WarehouseManagement Service.
"""

from __future__ import annotations

import logging
from typing import Any

from django.core.management.base import BaseCommand
from django.conf import settings

from apps.warehouse.elasticsearch.start_elasticsearch_indexes import run_warehouse_index_builder

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Initialize all Elasticsearch indexes for WarehouseManagement Service"

    def add_arguments(self, parser: Any) -> None:
        parser.add_argument("--force-rebuild", action="store_true", help="Force deletion and recreation of all indexes")
        parser.add_argument("--skip-warehouse", action="store_true", help="Skip Warehouse module index initialization")

    def handle(self, *args: Any, **options: Any) -> None:
        self.stdout.write(
            self.style.MIGRATE_HEADING("Initializing Elasticsearch Indexes — WarehouseManagement Service")
        )

        if not getattr(settings, "ELASTICSEARCH_STATUS", False):
            self.stdout.write(self.style.WARNING("ELASTICSEARCH_STATUS=False → All index operations skipped"))
            return

        builders = [
            ("Warehouse", run_warehouse_index_builder, options["skip_warehouse"]),
        ]

        success_count = 0
        for name, builder, skip in builders:
            if skip:
                self.stdout.write(f"Skipping {name} indexes (--skip flag)")
                continue

            self.stdout.write(f"Initializing {name} module indexes...")
            try:
                builder()
                self.stdout.write(self.style.SUCCESS(f"{name} indexes ready"))
                success_count += 1
            except Exception as exc:
                logger.critical(f"{name} index initialization failed", exc_info=True)
                self.stdout.write(self.style.ERROR(f"{name} index initialization failed"))
                if not settings.DEBUG:
                    raise

        self.stdout.write(
            self.style.SUCCESS(f"All done! {success_count}/1 module initialized successfully.")
        )
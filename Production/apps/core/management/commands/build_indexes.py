# apps/core/management/commands/init_elasticsearch_indexes.py
"""
Professional management command to initialize all Elasticsearch indexes
for the SlaughterERP - Production Service.
"""

from __future__ import annotations

import logging
from typing import Any

from django.core.management.base import BaseCommand
from django.conf import settings

# Import index builders
from apps.planning.elasticsearch.start_elasticsearch_indexes import run_planning_index_builder
from apps.production.elasticsearch.start_elasticsearch_indexes import run_production_index_builder
from apps.poultry_cutting_production.elasticsearch.start_elasticsearch_indexes import run_poultry_cutting_index_builder

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Initialize all Elasticsearch indexes for Production Service (planning, production, poultry_cutting)"

    def add_arguments(self, parser: Any) -> None:
        parser.add_argument(
            "--force-rebuild",
            action="store_true",
            help="Force deletion and recreation of all indexes (use with caution)",
        )
        parser.add_argument(
            "--skip-planning",
            action="store_true",
            help="Skip Planning module index initialization",
        )
        parser.add_argument(
            "--skip-production",
            action="store_true",
            help="Skip Production module index initialization",
        )
        parser.add_argument(
            "--skip-poultry",
            action="store_true",
            help="Skip Poultry Cutting Production module index initialization",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        self.stdout.write(
            self.style.MIGRATE_HEADING("Initializing Elasticsearch Indexes — Production Service")
        )

        if not getattr(settings, "ELASTICSEARCH_STATUS", False):
            self.stdout.write(
                self.style.WARNING("ELASTICSEARCH_STATUS=False → All index operations skipped")
            )
            return

        builders = [
            ("Planning", run_planning_index_builder, options["skip_planning"]),
            ("Production", run_production_index_builder, options["skip_production"]),
            ("Poultry Cutting", run_poultry_cutting_index_builder, options["skip_poultry"]),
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
            self.style.SUCCESS(f"All done! {success_count}/3 modules initialized successfully.")
        )
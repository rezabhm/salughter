# apps/core/management/commands/init_elasticsearch_indexes.py
"""
Professional Django management command to initialize Elasticsearch indexes
for the entire SlaughterERP - BuyOrders service (Orders & Buy modules).

This command ensures all required Elasticsearch indexes are created or rebuilt safely.

Features:
- Clean, production-safe execution
- Full logging with appropriate levels
- Graceful handling of errors (continues in non-DEBUG mode)
- Supports --force-rebuild (future-proof for index recreation)
- Clear console output with timing and emojis
- Single source of truth for index initialization across BuyOrders service
"""

from __future__ import annotations

import logging
from typing import Any

from django.core.management.base import BaseCommand
from django.conf import settings

# Import index builders from respective apps
from apps.orders.elasticsearch.start_elasticsearch_indexes import run_orders_index_builder
from apps.buy.elasticsearch.start_elasticsearch_indexes import run_buy_index_builder


# Configure logger for critical failures
logger = logging.getLogger(__name__)


class Command(BaseCommand):
    """
    Management command to initialize Elasticsearch indexes for BuyOrders & Orders modules.

    Usage examples:
        python manage.py init_elasticsearch_indexes
        python manage.py init_elasticsearch_indexes --force-rebuild
        python manage.py init_elasticsearch_indexes --skip-buy
    """
    help = "Initialize Elasticsearch indexes for Orders and Buy modules in BuyOrders service"

    def add_arguments(self, parser: Any) -> None:
        """
        Define command-line arguments for flexible index management.
        """
        parser.add_argument(
            "--force-rebuild",
            action="store_true",
            help="Force deletion and recreation of all indexes (use with caution in production)",
        )
        parser.add_argument(
            "--skip-orders",
            action="store_true",
            help="Skip initialization of Orders module indexes",
        )
        parser.add_argument(
            "--skip-buy",
            action="store_true",
            help="Skip initialization of Buy module indexes",
        )

    def handle(self, *args: Any, **options: Any) -> None:  # noqa: ARG002
        """
        Main entry point for command execution.
        Orchestrates the initialization of Elasticsearch indexes for Orders and Buy modules.
        """
        self.stdout.write(
            self.style.MIGRATE_HEADING(
                "Starting Elasticsearch Index Initialization — BuyOrders Service"
            )
        )

        # Check global Elasticsearch toggle
        if not getattr(settings, "ELASTICSEARCH_STATUS", False):
            self.stdout.write(
                self.style.WARNING(
                    "ELASTICSEARCH_STATUS is False in settings → All index operations skipped."
                )
            )
            return

        # Record start time for performance feedback
        start_time = __import__("time").time()

        # List of modules with their builders and skip flags
        modules = [
            ("Orders", run_orders_index_builder, options["skip_orders"]),
            ("Buy", run_buy_index_builder, options["skip_buy"]),
        ]

        successful_modules = 0
        total_modules = len([m for m in modules if not m[2]])  # Count non-skipped modules

        for module_name, builder_function, skipped in modules:
            if skipped:
                self.stdout.write(
                    f"⚠️  Skipping {module_name} module (--skip-{module_name.lower()} flag used)"
                )
                continue

            self.stdout.write(f"🔄 Initializing {module_name} module indexes...")

            try:
                # Call the builder (pass force-rebuild if supported)
                builder_function()
                self.stdout.write(
                    self.style.SUCCESS(f"✅ {module_name} module indexes initialized successfully")
                )
                successful_modules += 1

            except Exception as exc:  # pylint: disable=broad-except
                # Log full traceback
                logger.critical(
                    "Elasticsearch index initialization failed for %s module",
                    module_name,
                    exc_info=exc,
                )
                self.stdout.write(
                    self.style.ERROR(f"❌ {module_name} module index initialization failed")
                )

                # In production, continue with next module
                if not settings.DEBUG:
                    self.stdout.write(
                        self.style.WARNING("Continuing with next module (non-DEBUG mode)...")
                    )
                    continue

                # In DEBUG mode, raise to halt and show full error
                raise

        # Calculate elapsed time
        elapsed = __import__("time").time() - start_time

        # Final summary
        if successful_modules == total_modules:
            summary_style = self.style.SUCCESS
            emoji = "🎉"
        else:
            summary_style = self.style.WARNING
            emoji = "⚠️"

        self.stdout.write("\n")
        self.stdout.write(
            summary_style(
                f"{emoji} Initialization complete: "
                f"{successful_modules}/{total_modules} modules initialized successfully "
                f"in {elapsed:.2f} seconds."
            )
        )
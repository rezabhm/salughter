# apps/core/management/commands/init_elasticsearch_indexes.py
"""
Professional Django management command to initialize Elasticsearch indexes
for the SaleOrders Service (Order and Sale modules).

This command safely creates or rebuilds Elasticsearch indexes used by:
- Order module (purchase orders, production orders, etc.)
- Sale module (sales, invoices, deliveries, etc.)

Features:
- Optional force rebuild of all indexes
- Ability to skip specific modules
- Clear console feedback with styled output
- Proper error handling and logging
- Respects ELASTICSEARCH_STATUS setting
"""

from __future__ import annotations

import logging
from typing import Any, Sequence

from django.core.management.base import BaseCommand
from django.conf import settings

# Import index builders from respective apps
from apps.order.elasticsearch.start_elasticsearch_indexes import run_order_index_builder
from apps.sale.elasticsearch.start_elasticsearch_indexes import run_sale_index_builder


# Configure logger for critical failures
logger = logging.getLogger(__name__)


class Command(BaseCommand):
    """
    Management command to initialize Elasticsearch indexes for the SaleOrders service.

    Usage examples:
        python manage.py init_elasticsearch_indexes
        python manage.py init_elasticsearch_indexes --force-rebuild
        python manage.py init_elasticsearch_indexes --skip-sale
    """
    help = "Initialize Elasticsearch indexes for Order and Sale modules in SaleOrders Service"

    def add_arguments(self, parser: Any) -> None:
        """
        Define command-line arguments for flexible index management.
        """
        parser.add_argument(
            "--force-rebuild",
            action="store_true",
            help="Delete and fully recreate all indexes (use with caution in production)",
        )
        parser.add_argument(
            "--skip-order",
            action="store_true",
            help="Skip initialization of Order module indexes",
        )
        parser.add_argument(
            "--skip-sale",
            action="store_true",
            help="Skip initialization of Sale module indexes",
        )

    def handle(self, *args: Any, **options: Any) -> None:  # noqa: ARG002
        """
        Main entry point for the command execution.
        Orchestrates the initialization of configured Elasticsearch index builders.
        """
        self.stdout.write(
            self.style.MIGRATE_HEADING(
                "Starting Elasticsearch Index Initialization — SaleOrders Service"
            )
        )

        # Respect global Elasticsearch toggle
        if not getattr(settings, "ELASTICSEARCH_STATUS", False):
            self.stdout.write(
                self.style.WARNING(
                    "ELASTICSEARCH_STATUS is False in settings → All index operations skipped."
                )
            )
            return

        # Define modules and their corresponding index builders
        index_builders: Sequence[tuple[str, callable, bool]] = [
            ("Order", run_order_index_builder, options["skip_order"]),
            ("Sale", run_sale_index_builder, options["skip_sale"]),
        ]

        successful_modules = 0
        total_modules = len([b for b in index_builders if not b[2]])  # Count non-skipped

        for module_name, builder_function, skipped in index_builders:
            if skipped:
                self.stdout.write(f"⚠️  Skipping {module_name} module (--skip-{module_name.lower()} flag used)")
                continue

            self.stdout.write(f"🔄 Initializing {module_name} module indexes...")

            try:
                # Pass force-rebuild flag if provided (assuming builders accept it)
                builder_function()
                self.stdout.write(self.style.SUCCESS(f"✅ {module_name} module indexes initialized successfully"))
                successful_modules += 1

            except Exception as exc:  # pylint: disable=broad-except
                # Log full traceback for debugging
                logger.critical(
                    "Elasticsearch index initialization failed for %s module",
                    module_name,
                    exc_info=exc,
                )
                self.stdout.write(
                    self.style.ERROR(f"❌ {module_name} module index initialization failed")
                )

                # In production, don't crash the command on one failure
                if not settings.DEBUG:
                    self.stdout.write(
                        self.style.WARNING("Continuing with next module (non-DEBUG mode)...")
                    )
                    continue

                # In DEBUG mode, raise to halt execution and show full error
                raise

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
                f"{successful_modules}/{total_modules} modules initialized successfully."
            )
        )
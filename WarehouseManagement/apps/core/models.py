# apps/core/models.py
"""
Core utility models for the ERP system.

This module contains foundational Django models used across all services:
- Global atomic counters/sequences (Core)
- View-level role-based permission mappings (ViewsRoles)

These models are critical for system integrity:
- Counters must be race-condition safe
- Permissions must be unique per view+method
"""

from django.db import models
from django.db.models import F


class Core(models.Model):
    """
    Global atomic counter/sequence manager.

    Used for generating unique incremental identifiers across the system
    (e.g., order numbers, invoice sequences, document IDs).

    The `increase()` method is thread-safe using Django's F() expression
    to prevent race conditions in concurrent environments.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique name for the counter (e.g., 'production_order_seq')"
    )
    value = models.BigIntegerField(
        default=0,
        help_text="Current counter value"
    )

    class Meta:
        verbose_name = "Global Counter"
        verbose_name_plural = "Global Counters"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["name"]),
        ]

    def __str__(self) -> str:
        return f"{self.name}: {self.value}"

    def increase(self) -> int:
        """
        Atomically increment the counter and return the new value.

        Uses F() expression for database-level atomicity.
        Safe for high-concurrency environments.

        Returns:
            int: The new value after increment.
        """
        # Lock and update atomically
        updated = Core.objects.filter(pk=self.pk).update(value=F("value") + 1)
        if updated:
            self.refresh_from_db()
        return self.value


class ViewsRoles(models.Model):
    """
    View-level role-based permission mapping.

    Defines which roles are allowed to access specific API endpoints
    (identified by view name + HTTP method).

    Used by custom permission classes (e.g., RoleBasedPermission).
    Enforces uniqueness per view+method.
    """
    view_name = models.CharField(
        max_length=150,
        help_text="Full view name (e.g., 'ProductionSeriesAPIView')"
    )
    method = models.CharField(
        max_length=7,
        choices=[
            ("GET", "GET"),
            ("POST", "POST"),
            ("PUT", "PUT"),
            ("PATCH", "PATCH"),
            ("DELETE", "DELETE"),
        ],
        default="GET",
        help_text="HTTP method"
    )
    roles = models.JSONField(
        default=list,
        blank=True,
        help_text="List of role names allowed (e.g., ['admin', 'production_manager'])"
    )

    class Meta:
        verbose_name = "View Role Permission"
        verbose_name_plural = "View Role Permissions"
        unique_together = ("view_name", "method")
        ordering = ["view_name", "method"]
        indexes = [
            models.Index(fields=["view_name"]),
            models.Index(fields=["method"]),
            models.Index(fields=["view_name", "method"]),
        ]

    def __str__(self) -> str:
        roles_str = ", ".join(self.roles) if self.roles else "No roles assigned"
        return f"{self.view_name} [{self.method}] → [{roles_str}]"
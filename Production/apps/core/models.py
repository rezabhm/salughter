# apps/core/models.py
"""
Core utility models for the Production service.

This module contains foundational Django models used across the system:
- Global counters/sequences
- View-level role-based permission mappings for API endpoints
"""

from django.db import models


class Core(models.Model):
    """
    Global counter/sequence model.

    Used for generating unique incremental values across the system
    (e.g., document numbers, order IDs, invoice sequences).
    Thread-safe increment via the `increase()` method.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique identifier for the counter (e.g., 'purchase_order_seq')"
    )
    value = models.IntegerField(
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

        Uses Django's F() expression to avoid race conditions in concurrent environments.

        Returns:
            int: The new counter value after increment.
        """
        from django.db.models import F

        self.refresh_from_db(fields=["value"])
        Core.objects.filter(pk=self.pk).update(value=F("value") + 1)
        self.refresh_from_db()
        return self.value


class ViewsRoles(models.Model):
    """
    View-level role-based permission mapping.

    Defines which roles are allowed to access specific API endpoints
    (identified by view name + HTTP method). Used by custom permission classes.
    """
    view_name = models.CharField(
        max_length=100,
        help_text="Name of the view/function (e.g., 'ProductionOrderAPIView')"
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
        help_text="HTTP method for the endpoint"
    )
    roles = models.JSONField(
        default=list,
        help_text="List of role names allowed to access this endpoint (e.g., ['admin', 'manager'])"
    )

    class Meta:
        verbose_name = "View Role Permission"
        verbose_name_plural = "View Role Permissions"
        unique_together = ("view_name", "method")
        ordering = ["view_name", "method"]
        indexes = [
            models.Index(fields=["view_name"]),
            models.Index(fields=["method"]),
        ]

    def __str__(self) -> str:
        roles_str = ", ".join(self.roles) if self.roles else "No roles"
        return f"{self.view_name} [{self.method}] → {roles_str}"
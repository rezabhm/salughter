# apps/core/models.py
"""
Core application models.

Contains global configuration and role-based view access control models.
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _


class Core(models.Model):
    """
    Global key-value configuration store.

    Used for counters, feature flags, or any integer-based global setting.
    Example: order counters, notification counts, etc.
    """
    name = models.CharField(
        max_length=255,
        unique=True,
        verbose_name=_("Name"),
        help_text=_("Unique identifier for the configuration key"),
    )
    value = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name=_("Value"),
        help_text=_("Current integer value"),
    )

    class Meta:
        verbose_name = _("Core Configuration")
        verbose_name_plural = _("Core Configurations")
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} = {self.value}"

    def increase(self, amount: int = 1) -> int:
        """
        Atomically increase the value and return the new value.

        Uses F() expression to prevent race conditions in concurrent environments.
        """
        from django.db.models import F

        Core.objects.filter(pk=self.pk).update(value=F("value") + amount)
        self.refresh_from_db()
        return self.value

    def decrease(self, amount: int = 1) -> int:
        """Atomically decrease the value (with min=0 protection)."""
        from django.db.models import F

        Core.objects.filter(pk=self.pk).update(
            value=models.Case(
                models.When(value__gte=amount, then=F("value") - amount),
                default=models.Value(0),
                output_field=models.IntegerField(),
            )
        )
        self.refresh_from_db()
        return self.value


class ViewsRoles(models.Model):
    """
    Role-based access control for API views.

    Defines which roles are allowed to access specific view + HTTP method combinations.
    """
    HTTP_METHOD_CHOICES = [
        ("GET", "GET"),
        ("POST", "POST"),
        ("PUT", "PUT"),
        ("PATCH", "PATCH"),
        ("DELETE", "DELETE"),
    ]

    view_name = models.CharField(
        max_length=100,
        verbose_name=_("View Name"),
        help_text=_("Exact name of the view function or class-based view"),
    )
    method = models.CharField(
        max_length=7,
        choices=HTTP_METHOD_CHOICES,
        default="GET",
        verbose_name=_("HTTP Method"),
    )
    roles = models.JSONField(
        default=list,
        verbose_name=_("Allowed Roles"),
        help_text=_("List of role names (strings) allowed to access this endpoint"),
    )

    class Meta:
        unique_together = ("view_name", "method")
        verbose_name = _("View Role Permission")
        verbose_name_plural = _("View Role Permissions")
        ordering = ["view_name", "method"]

    def __str__(self) -> str:
        return f"{self.view_name} [{self.method}] → {self.roles or 'No roles'}"

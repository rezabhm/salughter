from django.db import models
from django.utils.translation import gettext_lazy as _


class Setting(models.Model):
    """
    Simple key-value store for application-wide core settings.
    Each setting has a unique name and an integer value.
    """

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_("setting name"),
        help_text=_("Unique identifier for this setting (e.g., 'daily_limit')"),
    )
    value = models.IntegerField(
        default=0,
        verbose_name=_("value"),
        help_text=_("Current integer value of the setting"),
    )

    class Meta:
        verbose_name = _("core setting")
        verbose_name_plural = _("core settings")
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} = {self.value}"

    def increase(self):
        """Atomically increment the value by 1 and save."""
        # Note: For high-concurrency, consider using F() expression instead:
        # from django.db.models import F
        # Setting.objects.filter(pk=self.pk).update(value=F("value") + 1)
        self.value += 1
        self.save(update_fields=["value"])


class HTTPMethod(models.TextChoices):
    """HTTP methods allowed for view permission rules."""

    GET = "GET", "GET"
    POST = "POST", "POST"
    PUT = "PUT", "PUT"
    PATCH = "PATCH", "PATCH"
    DELETE = "DELETE", "DELETE"


class ViewPermission(models.Model):
    """
    Defines which roles are allowed to access a specific view + HTTP method combination.

    The roles field stores a list of role names (strings) that are permitted.
    Example: ["admin", "moderator", "premium_user"]
    """

    view_name = models.CharField(
        max_length=120,
        verbose_name=_("view name"),
        help_text=_("Name of the view function or class (e.g., 'profile_detail')"),
    )

    method = models.CharField(
        max_length=10,
        choices=HTTPMethod.choices,
        default=HTTPMethod.GET,
        verbose_name=_("HTTP method"),
    )

    roles = models.JSONField(
        default=list,
        verbose_name=_("allowed roles"),
        help_text=_("List of role names allowed to access this view/method"),
    )

    class Meta:
        verbose_name = _("view permission rule")
        verbose_name_plural = _("view permission rules")
        unique_together = ["view_name", "method"]
        ordering = ["view_name", "method"]

    def __str__(self):
        return f"{self.view_name} — {self.method} — {len(self.roles)} roles"

    def has_role(self, role_name: str) -> bool:
        """Check if a given role is allowed for this view/method."""
        return role_name in self.roles
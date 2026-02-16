# apps/core/admin.py
"""
Admin configuration for core utility models.

Provides enhanced administrative interfaces for:
- Global counters (Core)
- View-level role permissions (ViewsRoles)

Features senior-level improvements:
- Custom actions for safe counter increments
- Readable JSON field previews
- Optimized list displays and filters
- Protection against accidental modifications
"""

from django.contrib import admin

from apps.core.models import Core, ViewsRoles


@admin.register(Core)
class CoreAdmin(admin.ModelAdmin):
    """
    Admin interface for global counters/sequences.

    Displays current values and provides safe increment action.
    Prevents direct editing of the value field to ensure atomic increments.
    """
    list_display = ("name", "value", "last_updated")
    list_display_links = ("name",)
    search_fields = ("name",)
    readonly_fields = ("value",)  # Prevent manual edits – use action instead
    ordering = ("name",)

    actions = ["increase_selected"]

    def last_updated(self, obj):
        """Placeholder for last update time (add DateTimeField if needed)."""
        return "—"
    last_updated.short_description = "Last Updated"

    def increase_selected(self, request, queryset):
        """
        Custom action to safely increment selected counters by 1.

        Uses the model's atomic increase() method to avoid race conditions.
        """
        updated_count = 0
        for obj in queryset:
            obj.increase()
            updated_count += 1

        if updated_count == 1:
            message = "1 counter was successfully incremented."
        else:
            message = f"{updated_count} counters were successfully incremented."

        self.message_user(request, message)

    increase_selected.short_description = "Increment value by 1 (selected counters)"


@admin.register(ViewsRoles)
class ViewsRolesAdmin(admin.ModelAdmin):
    """
    Admin interface for view-level role-based permissions.

    Provides clear visibility into API endpoint access control with
    readable role lists and filtering by method/view.
    """
    list_display = ("view_name", "method", "roles_preview", "roles_count")
    list_filter = ("method", "view_name")
    search_fields = ("view_name",)
    ordering = ("view_name", "method")

    readonly_fields = ("roles_preview",)

    def roles_preview(self, obj):
        """
        Display a truncated, readable preview of allowed roles.

        Limits output to prevent overwhelming the admin interface.
        """
        if not obj.roles:
            return "—"

        roles_list = obj.roles if isinstance(obj.roles, list) else []
        preview = ", ".join(roles_list[:6])
        if len(roles_list) > 6:
            preview += f", ... (+{len(roles_list) - 6} more)"
        return preview

    roles_preview.short_description = "Allowed Roles"

    def roles_count(self, obj):
        """Show total number of assigned roles."""
        if not obj.roles:
            return 0
        return len(obj.roles) if isinstance(obj.roles, list) else 0

    roles_count.short_description = "Role Count"
    roles_count.admin_order_field = "roles"  # Enable sorting if needed
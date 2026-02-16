# apps/core/admin.py
from django.contrib import admin

from apps.core.models import Core, ViewsRoles


@admin.register(Core)
class CoreAdmin(admin.ModelAdmin):
    """
    Admin interface for the Core model.
    Used to manage global counters or configuration values (e.g., sequence numbers, counters).
    """
    list_display = ("name", "value", "last_modified")
    list_display_links = ("name",)
    search_fields = ("name",)
    readonly_fields = ("value",)  # Prevent manual editing of counter value
    ordering = ("name",)

    def last_modified(self, obj):
        """Display the last update timestamp for better audit visibility."""
        return obj._state.fields_cache.get("modified_at") or "N/A"
        # Note: If you add a DateTimeField for tracking updates, use it here instead

    last_modified.short_description = "Last Modified"

    actions = ["increase_selected"]

    def increase_selected(self, request, queryset):
        """
        Custom admin action to increase the value of selected Core entries by 1.
        Useful for manual counter adjustments while preserving audit trail.
        """
        updated_count = 0
        for obj in queryset:
            obj.increase()
            updated_count += 1

        if updated_count == 1:
            message = f"1 entry was successfully increased."
        else:
            message = f"{updated_count} entries were successfully increased."

        self.message_user(request, message)

    increase_selected.short_description = "Increase value by 1 (selected entries)"


@admin.register(ViewsRoles)
class ViewsRolesAdmin(admin.ModelAdmin):
    """
    Admin interface for managing view-level role permissions.
    Maps API endpoints (view + method) to allowed roles.
    """
    list_display = ("view_name", "method", "roles_preview", "roles_count")
    list_filter = ("method", "view_name")
    search_fields = ("view_name",)
    ordering = ("view_name", "method")

    # Optional: Make JSON field more readable in detail view
    readonly_fields = ("roles_preview",)

    def roles_preview(self, obj):
        """
        Show a readable preview of the roles JSON field.
        Limits output to avoid overwhelming the admin interface.
        """
        if not obj.roles:
            return "-"

        # Pretty-print first few roles
        roles_list = obj.roles if isinstance(obj.roles, list) else list(obj.roles.keys())
        preview = ", ".join(str(role) for role in roles_list[:5])
        if len(roles_list) > 5:
            preview += f", ... (+{len(roles_list) - 5} more)"
        return preview

    roles_preview.short_description = "Allowed Roles"

    def roles_count(self, obj):
        """Display the number of roles/permissions assigned."""
        if not obj.roles:
            return 0
        return len(obj.roles) if isinstance(obj.roles, list) else len(obj.roles.keys())

    roles_count.short_description = "Roles Count"

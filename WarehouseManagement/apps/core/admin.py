# apps/core/admin.py
"""
Admin configuration for core utility models.

Provides enhanced, secure administrative interfaces for:
- Global atomic counters (Core)
- View-level role-based permissions (ViewsRoles)

Features senior-level improvements:
- Atomic counter increment action (race-condition safe)
- Readable JSON role previews with truncation
- Optimized list displays, filters, and search
- Protection against accidental modifications
"""

from django.contrib import admin
from django.utils.html import format_html

from apps.core.models import Core, ViewsRoles


@admin.register(Core)
class CoreAdmin(admin.ModelAdmin):
    """
    Admin interface for global counters/sequences.

    Displays current values and provides safe atomic increment action.
    Prevents direct editing of the value field to ensure integrity.
    """
    list_display = ("name", "value", "actions_column")
    list_display_links = ("name",)
    search_fields = ("name",)
    readonly_fields = ("value",)  # Prevent manual edits – use action instead
    ordering = ("name",)

    def actions_column(self, obj):
        """Custom column to show available actions."""
        return format_html(
            '<a class="button" href="#" onclick="increment_counter({}); return false;">Increment</a>',
            obj.pk
        )
    actions_column.short_description = "Actions"

    actions = ["increase_selected"]

    def increase_selected(self, request, queryset):
        """
        Custom admin action to safely increment selected counters by 1.

        Uses the model's atomic increase() method.
        """
        updated_count = 0
        messages = []
        for obj in queryset:
            old_value = obj.value
            obj.increase()
            updated_count += 1
            messages.append(f"{obj.name}: {old_value} → {obj.value}")

        if updated_count == 1:
            message = "1 counter was successfully incremented."
        else:
            message = f"{updated_count} counters were successfully incremented."

        self.message_user(request, message + "<br>" + "<br>".join(messages), level="success")

    increase_selected.short_description = "Increment value by 1 (selected counters)"


@admin.register(ViewsRoles)
class ViewsRolesAdmin(admin.ModelAdmin):
    """
    Admin interface for view-level role-based permissions.

    Provides clear visibility into API endpoint access control with
    readable role previews, filtering by method/view, and role count.
    """
    list_display = ("view_name", "method", "roles_preview", "roles_count")
    list_filter = ("method", "view_name")
    search_fields = ("view_name",)
    ordering = ("view_name", "method")

    readonly_fields = ("roles_preview", "roles_count")

    def roles_preview(self, obj):
        """
        Display a truncated, readable preview of allowed roles.

        Limits to 6 roles to prevent overwhelming the interface.
        """
        if not obj.roles:
            return format_html("<em>No roles assigned</em>")

        roles_list = obj.roles if isinstance(obj.roles, list) else []
        preview_roles = roles_list[:6]
        preview = ", ".join(preview_roles)

        if len(roles_list) > 6:
            preview += format_html(" <strong>(+{} more)</strong>", len(roles_list) - 6)

        return format_html("<code>{}</code>", preview)

    roles_preview.short_description = "Allowed Roles"

    def roles_count(self, obj):
        """Display total number of assigned roles."""
        count = len(obj.roles) if obj.roles and isinstance(obj.roles, list) else 0
        return count

    roles_count.short_description = "Role Count"
    roles_count.admin_order_field = "roles"  # Enable sorting (requires custom query if needed)
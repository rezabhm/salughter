# apps/core/admin.py
"""
Admin configuration for core models.
"""

from django.contrib import admin

from .models import Core, ViewsRoles


@admin.register(Core)
class CoreAdmin(admin.ModelAdmin):
    list_display = ("name", "value")
    search_fields = ("name",)
    readonly_fields = ("name",)
    list_editable = ("value",)


@admin.register(ViewsRoles)
class ViewsRolesAdmin(admin.ModelAdmin):
    list_display = ("view_name", "method", "role_summary")
    list_filter = ("method",)
    search_fields = ("view_name",)

    def role_summary(self, obj):
        roles = obj.roles or []
        return ", ".join(roles) if roles else "No roles assigned"
    role_summary.short_description = "Allowed Roles"

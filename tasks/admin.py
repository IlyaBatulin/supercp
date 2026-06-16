from django.contrib import admin

from .models import AccessAuditLog


@admin.register(AccessAuditLog)
class AccessAuditLogAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "event_type", "login", "role", "node", "ip_address")
    list_filter = ("event_type", "role")
    search_fields = ("login", "ip_address", "detail")
    readonly_fields = (
        "timestamp",
        "event_type",
        "login",
        "role",
        "node",
        "ip_address",
        "user_agent",
        "detail",
    )

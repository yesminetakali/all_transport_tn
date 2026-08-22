from django.contrib import admin

from apps.notifications.models import Notification, AlertRule


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ["user", "type", "titre", "is_read", "is_sent", "created_at"]
    list_filter = ["type", "is_read", "is_sent"]
    search_fields = ["user__email", "titre", "message"]
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(AlertRule)
class AlertRuleAdmin(admin.ModelAdmin):
    list_display = ["nom", "type_notification", "is_active", "derniere_execution"]
    list_filter = ["is_active", "type_notification"]
    search_fields = ["nom"]
    readonly_fields = ["id", "derniere_execution"]
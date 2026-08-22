from rest_framework import serializers

from apps.notifications.models import Notification, AlertRule


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "id", "type", "titre", "message", "is_read", "is_sent",
            "sent_at", "reference_id", "created_at",
        ]
        read_only_fields = ["id", "is_sent", "sent_at", "created_at"]


class AlertRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertRule
        fields = ["id", "nom", "type_notification", "is_active", "derniere_execution"]
        read_only_fields = ["id", "derniere_execution"]
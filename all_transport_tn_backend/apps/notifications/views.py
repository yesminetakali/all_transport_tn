from rest_framework import viewsets, permissions
from rest_framework.decorators import action

from apps.core.mixins import APIResponseMixin
from apps.core.pagination import StandardResultsPagination
from apps.core.responses import APIResponse
from apps.core.permissions import IsAdmin

from apps.notifications.models import Notification, AlertRule
from apps.notifications.serializers import NotificationSerializer, AlertRuleSerializer
from apps.notifications.permissions import IsOwnerOrAdmin


class NotificationViewSet(APIResponseMixin, viewsets.ReadOnlyModelViewSet):
    """
    /api/v1/notifications/
    Chaque utilisateur ne voit que ses propres notifications.
    Lecture seule côté API : les notifications sont générées par le
    système (tâches Celery), jamais créées directement par un utilisateur.
    """
    serializer_class = NotificationSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    filterset_fields = ["type", "is_read"]

    def get_queryset(self):
        qs = Notification.objects.all()
        if self.request.user.is_admin:
            return qs
        return qs.filter(user=self.request.user)

    @action(detail=True, methods=["post"], url_path="marquer-lue")
    def marquer_lue(self, request, pk=None):
        notification = self.get_object()
        notification.marquer_lue()
        return APIResponse.success(
            data=NotificationSerializer(notification).data,
            message="Notification marquée comme lue.",
        )

    @action(detail=False, methods=["post"], url_path="tout-marquer-lu")
    def tout_marquer_lu(self, request):
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return APIResponse.success(message="Toutes les notifications ont été marquées comme lues.")


class AlertRuleViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """/api/v1/notifications/regles-alerte/ — admin uniquement."""
    queryset = AlertRule.objects.all()
    serializer_class = AlertRuleSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [IsAdmin]
    filterset_fields = ["is_active", "type_notification"]
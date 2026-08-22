from rest_framework import viewsets, permissions

from apps.core.mixins import APIResponseMixin
from apps.core.pagination import StandardResultsPagination
from apps.transport.models import MoyenTransport
from apps.transport.serializers import MoyenTransportSerializer
from apps.transport.permissions import IsOwnerOperatorOrReadOnly


class MoyenTransportViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    /api/v1/moyens-transport/
    Lecture publique (authentifiée), écriture réservée aux opérateurs
    propriétaires ou aux admins.
    """
    queryset = MoyenTransport.objects.select_related("operator", "operator__user").all()
    serializer_class = MoyenTransportSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [permissions.IsAuthenticated, IsOwnerOperatorOrReadOnly]
    filterset_fields = ["type", "statut", "operator"]
    search_fields = ["immatriculation", "marque", "modele"]
    ordering_fields = ["created_at", "capacite"]

    def perform_create(self, serializer):
        # Si l'utilisateur est opérateur, on force son propre OperatorProfile
        # (empêche un opérateur de créer un véhicule pour un autre organisme).
        user = self.request.user
        if user.is_operator and hasattr(user, "operator_profile"):
            serializer.save(operator=user.operator_profile)
        else:
            serializer.save()
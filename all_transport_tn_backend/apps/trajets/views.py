from rest_framework import viewsets, permissions

from apps.core.mixins import APIResponseMixin, MultiSerializerMixin, SoftDeleteViewSetMixin
from apps.core.pagination import StandardResultsPagination
from apps.trajets.models import Trajet
from apps.trajets.serializers import TrajetSerializer, TrajetListSerializer
from apps.trajets.permissions import IsOwnerOperatorOrReadOnly


class TrajetViewSet(APIResponseMixin, MultiSerializerMixin, SoftDeleteViewSetMixin, viewsets.ModelViewSet):
    """
    /api/v1/trajets/
    Lecture publique (authentifiée) ; écriture réservée à l'opérateur
    propriétaire du moyen de transport ou à un admin.
    """
    queryset = Trajet.objects.select_related(
        "moyen_transport", "moyen_transport__operator", "moyen_transport__operator__user"
    ).all()
    serializer_class = TrajetSerializer
    serializer_action_map = {
        "list": TrajetListSerializer,
    }
    pagination_class = StandardResultsPagination
    permission_classes = [permissions.IsAuthenticated, IsOwnerOperatorOrReadOnly]
    filterset_fields = ["etat", "depart_lieu", "arrivee_lieu", "moyen_transport"]
    search_fields = ["depart_lieu", "arrivee_lieu"]
    ordering_fields = ["depart_datetime", "cout", "distance"]

    def perform_create(self, serializer):
        trajet = serializer.save()
        trajet.full_clean()
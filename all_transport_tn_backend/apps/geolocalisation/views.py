from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from django.db.models import Max

from apps.core.mixins import APIResponseMixin
from apps.core.pagination import TimestampCursorPagination
from apps.core.responses import APIResponse

from apps.geolocalisation.models import PositionGPS
from apps.geolocalisation.serializers import PositionGPSSerializer, DernierePositionSerializer
from apps.geolocalisation.permissions import CanPublishPosition


class PositionGPSViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    /api/v1/geolocalisation/positions/
    Flux à forte volumétrie : pagination par curseur (pas de page number,
    évite le "page drift" avec les insertions constantes).
    """
    queryset = PositionGPS.objects.select_related("moyen_transport").all()
    serializer_class = PositionGPSSerializer
    pagination_class = TimestampCursorPagination
    permission_classes = [permissions.IsAuthenticated, CanPublishPosition]
    filterset_fields = ["moyen_transport"]
    ordering = "-date_heure"

    def get_queryset(self):
        qs = super().get_queryset()
        moyen_transport_id = self.request.query_params.get("moyen_transport")
        if moyen_transport_id:
            qs = qs.filter(moyen_transport_id=moyen_transport_id)
        return qs

    @action(detail=False, methods=["get"], url_path="dernieres-positions")
    def dernieres_positions(self, request):
        """
        Renvoie la dernière position connue de chaque moyen de transport
        actuellement en service — utile pour afficher tous les véhicules
        sur une carte en temps réel.
        """
        latest_ids = (
            PositionGPS.objects.values("moyen_transport")
            .annotate(latest=Max("date_heure"))
            .values_list("latest", flat=True)
        )
        positions = (
            PositionGPS.objects.filter(date_heure__in=latest_ids)
            .select_related("moyen_transport")
            .order_by("moyen_transport_id", "-date_heure")
            .distinct("moyen_transport_id")
        )
        serializer = DernierePositionSerializer(positions, many=True)
        return APIResponse.success(data=serializer.data)
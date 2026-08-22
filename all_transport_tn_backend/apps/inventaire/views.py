from rest_framework import viewsets, permissions

from apps.core.mixins import APIResponseMixin
from apps.core.pagination import StandardResultsPagination
from apps.transport.models import MoyenTransport

from apps.inventaire.models import Maintenance, DocumentVehicule
from apps.inventaire.serializers import (
    MaintenanceSerializer, DocumentVehiculeSerializer, FicheVehiculeSerializer,
)
from apps.inventaire.permissions import IsOperatorOwnerOrAdmin


class FicheVehiculeViewSet(APIResponseMixin, viewsets.ReadOnlyModelViewSet):
    """/api/v1/inventaire/vehicules/ — vue d'ensemble de la flotte."""
    queryset = MoyenTransport.objects.select_related(
        "operator", "chauffeur_actuel", "chauffeur_actuel__user"
    ).prefetch_related("maintenances", "documents").all()
    serializer_class = FicheVehiculeSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["type", "statut", "ville_actuelle", "operator"]
    search_fields = ["immatriculation"]


class MaintenanceViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """/api/v1/inventaire/maintenances/"""
    serializer_class = MaintenanceSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [permissions.IsAuthenticated, IsOperatorOwnerOrAdmin]
    filterset_fields = ["type_maintenance", "moyen_transport"]

    def get_queryset(self):
        qs = Maintenance.objects.select_related("moyen_transport", "moyen_transport__operator").all()
        if self.request.user.is_admin:
            return qs
        return qs.filter(moyen_transport__operator__user=self.request.user)


class DocumentVehiculeViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """/api/v1/inventaire/documents/"""
    serializer_class = DocumentVehiculeSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [permissions.IsAuthenticated, IsOperatorOwnerOrAdmin]
    filterset_fields = ["type_document", "moyen_transport"]

    def get_queryset(self):
        qs = DocumentVehicule.objects.select_related("moyen_transport", "moyen_transport__operator").all()
        if self.request.user.is_admin:
            return qs
        return qs.filter(moyen_transport__operator__user=self.request.user)

"""
Views for reservations and simulated payments.
"""
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import models
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied

from apps.core.mixins import APIResponseMixin, SoftDeleteViewSetMixin
from apps.core.pagination import StandardResultsPagination
from apps.core.responses import APIResponse
from apps.core.exceptions import ResourceConflict

from apps.reservations.models import Reservation, Paiement
from apps.reservations.serializers import ReservationSerializer, PaiementSerializer
from apps.reservations.permissions import IsOwnerOrAdmin


class ReservationViewSet(APIResponseMixin, SoftDeleteViewSetMixin, viewsets.ModelViewSet):
    """
    /api/v1/reservations/
    Chaque utilisateur ne voit que ses propres réservations (sauf admin,
    et sauf opérateur qui voit aussi les réservations sur ses trajets).
    """
    serializer_class = ReservationSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    filterset_fields = ["statut", "trajet"]

    def get_queryset(self):
        qs = Reservation.objects.select_related("user", "trajet", "paiement").all()
        user = self.request.user
        if user.is_admin:
            return qs
        if user.is_operator and hasattr(user, "operator_profile"):
            return qs.filter(
                models.Q(user=user) | models.Q(trajet__moyen_transport__operator__user=user)
            )
        return qs.filter(user=user)

    def perform_create(self, serializer):
        if not (self.request.user.is_passenger or self.request.user.is_admin):
            raise PermissionDenied("Seuls les passagers peuvent créer une réservation.")
        serializer.save()

    @action(detail=True, methods=["post"], url_path="annuler")
    def annuler(self, request, pk=None):
        reservation = self.get_object()
        try:
            reservation.cancel()
        except DjangoValidationError as exc:
            message = exc.message if hasattr(exc, "message") else str(exc)
            return APIResponse.error(message=message)
        return APIResponse.success(
            data=ReservationSerializer(reservation).data,
            message="Réservation annulée avec succès.",
        )

        


class PaiementViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    /api/v1/reservations/paiements/
    Paiement simulé : aucune vraie passerelle bancaire.

    - confirmer/         : simule un paiement manuel réussi
    - echouer/            : simule un paiement manuel échoué
    - payer-abonnement/   : paie via l'abonnement actif de l'utilisateur,
                             s'il en existe un valide
    """
    serializer_class = PaiementSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    filterset_fields = ["statut", "methode"]

    def get_queryset(self):
        qs = Paiement.objects.select_related("reservation", "reservation__user").all()
        if self.request.user.is_admin:
            return qs
        return qs.filter(reservation__user=self.request.user)

    def perform_create(self, serializer):
        reservation = serializer.validated_data["reservation"]
        if hasattr(reservation, "paiement"):
            raise ResourceConflict("Un paiement existe déjà pour cette réservation.")
        serializer.save()

    @action(detail=True, methods=["post"], url_path="confirmer")
    def confirmer(self, request, pk=None):
        """Simule un paiement réussi (carte / espèces / crédit téléphonique)."""
        paiement = self.get_object()
        paiement.marquer_reussi()
        return APIResponse.success(
            data=PaiementSerializer(paiement).data,
            message="Paiement simulé réussi. Réservation confirmée.",
        )

    @action(detail=True, methods=["post"], url_path="echouer")
    def echouer(self, request, pk=None):
        """Simule un paiement échoué."""
        paiement = self.get_object()
        paiement.marquer_echoue()
        return APIResponse.success(
            data=PaiementSerializer(paiement).data,
            message="Paiement simulé échoué. Réservation annulée, places restituées.",
        )

    @action(detail=True, methods=["post"], url_path="payer-abonnement")
    def payer_abonnement(self, request, pk=None):
        """Paie directement via l'abonnement actif de l'utilisateur (si valide)."""
        paiement = self.get_object()
        try:
            paiement.payer_avec_abonnement()
        except DjangoValidationError as exc:
            message = exc.message if hasattr(exc, "message") else str(exc)
            return APIResponse.error(message=message)
        return APIResponse.success(
            data=PaiementSerializer(paiement).data,
            message="Paiement effectué via abonnement. Réservation confirmée.",
        )

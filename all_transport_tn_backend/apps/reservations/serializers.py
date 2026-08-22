"""
Serializers for reservations and simulated payments.
"""
from rest_framework import serializers

from apps.core.constants import MethodePaiement
from apps.reservations.models import Reservation, Paiement
from apps.trajets.serializers import TrajetListSerializer


class PaiementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Paiement
        fields = [
            "id", "reservation", "montant", "methode", "statut",
            "reference_transaction", "created_at",
        ]
        read_only_fields = ["id", "statut", "reference_transaction", "created_at"]

    def validate(self, attrs):
        methode = attrs.get("methode")
        reservation = attrs.get("reservation")

        if methode == MethodePaiement.ABONNEMENT and reservation:
            if reservation.user.active_subscription is None:
                raise serializers.ValidationError(
                    {"methode": "Aucun abonnement valide sur ce compte. "
                                "Choisissez une autre méthode de paiement."}
                )
        return attrs


class ReservationSerializer(serializers.ModelSerializer):
    trajet_detail = TrajetListSerializer(source="trajet", read_only=True)
    paiement = PaiementSerializer(read_only=True)

    class Meta:
        model = Reservation
        fields = [
            "id", "user", "trajet", "trajet_detail", "nombre_places",
            "statut", "paiement", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "user", "statut", "created_at", "updated_at"]

    def validate(self, attrs):
        trajet = attrs.get("trajet") or getattr(self.instance, "trajet", None)
        nombre_places = attrs.get("nombre_places") or getattr(self.instance, "nombre_places", None)

        if trajet and nombre_places and trajet.places_disponibles < nombre_places:
            raise serializers.ValidationError(
                {"nombre_places": "Nombre de places demandé supérieur aux places disponibles."}
            )
        return attrs

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
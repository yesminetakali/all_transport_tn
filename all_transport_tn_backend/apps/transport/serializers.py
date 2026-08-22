from rest_framework import serializers

from apps.transport.models import MoyenTransport
from apps.users.serializers import OperatorProfileSerializer


class MoyenTransportSerializer(serializers.ModelSerializer):
    operator_detail = OperatorProfileSerializer(source="operator", read_only=True)
    is_disponible = serializers.BooleanField(read_only=True)

    class Meta:
        model = MoyenTransport
        fields = [
            "id", "type", "capacite", "statut", "operator", "operator_detail",
            "chauffeur_actuel", "immatriculation", "marque", "modele",
            "is_disponible", "created_at", "updated_at",
        ]

    def validate_operator(self, value):
        """Un opérateur doit être vérifié avant de pouvoir publier des véhicules."""
        if not value.is_verified_operator:
            raise serializers.ValidationError(
                "Cet organisme n'est pas encore vérifié par un administrateur."
            )
        return value
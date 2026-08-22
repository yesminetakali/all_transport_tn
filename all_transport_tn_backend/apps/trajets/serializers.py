from rest_framework import serializers

from apps.trajets.models import Trajet
from apps.transport.serializers import MoyenTransportSerializer


class TrajetSerializer(serializers.ModelSerializer):
    moyen_transport_detail = MoyenTransportSerializer(source="moyen_transport", read_only=True)
    duree = serializers.DurationField(read_only=True)
    is_complet = serializers.BooleanField(read_only=True)

    class Meta:
        model = Trajet
        fields = [
            "id", "depart_lieu", "depart_datetime", "arrivee_lieu", "arrivee_datetime",
            "duree", "distance", "cout", "etat", "moyen_transport", "moyen_transport_detail",
            "places_disponibles", "is_complet", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "duree", "places_disponibles", "is_complet", "created_at", "updated_at"]

    def validate(self, attrs):
        instance = Trajet(**{**(self.instance.__dict__ if self.instance else {}), **attrs})
        instance.clean()
        return attrs


class TrajetListSerializer(serializers.ModelSerializer):
    """Version allégée pour les listes (moins de requêtes, moins de payload)."""
    moyen_transport_type = serializers.CharField(source="moyen_transport.type", read_only=True)

    class Meta:
        model = Trajet
        fields = [
            "id", "depart_lieu", "depart_datetime", "arrivee_lieu", "arrivee_datetime",
            "cout", "etat", "places_disponibles", "moyen_transport_type",
        ]
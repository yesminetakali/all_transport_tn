from rest_framework import serializers

from apps.geolocalisation.models import PositionGPS


class PositionGPSSerializer(serializers.ModelSerializer):
    class Meta:
        model = PositionGPS
        fields = ["id", "moyen_transport", "latitude", "longitude", "date_heure"]
        read_only_fields = ["id", "date_heure"]


class DernierePositionSerializer(serializers.ModelSerializer):
    """Version allégée pour l'affichage carte en temps réel (liste de véhicules)."""
    moyen_transport_type = serializers.CharField(source="moyen_transport.type", read_only=True)
    immatriculation = serializers.CharField(source="moyen_transport.immatriculation", read_only=True)

    class Meta:
        model = PositionGPS
        fields = [
            "id", "moyen_transport", "moyen_transport_type", "immatriculation",
            "latitude", "longitude", "date_heure",
        ]
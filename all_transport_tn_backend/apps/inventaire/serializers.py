from rest_framework import serializers

from apps.inventaire.models import Maintenance, DocumentVehicule
from apps.transport.models import MoyenTransport


class MaintenanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Maintenance
        fields = [
            "id", "moyen_transport", "type_maintenance", "date_intervention",
            "kilometrage", "cout", "description", "prochaine_echeance", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class DocumentVehiculeSerializer(serializers.ModelSerializer):
    est_expire = serializers.BooleanField(read_only=True)
    expire_bientot = serializers.BooleanField(read_only=True)

    class Meta:
        model = DocumentVehicule
        fields = [
            "id", "moyen_transport", "type_document", "date_expiration",
            "fichier", "numero_reference", "est_expire", "expire_bientot", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class FicheVehiculeSerializer(serializers.ModelSerializer):
    """
    Fiche complète d'un véhicule : matricule, statut, ville, chauffeur,
    dernière maintenance, documents à surveiller.
    """
    chauffeur_nom = serializers.SerializerMethodField()
    operator_nom = serializers.CharField(source="operator.organisation_name", read_only=True)
    derniere_maintenance = serializers.SerializerMethodField()
    documents_expirant_bientot = serializers.SerializerMethodField()

    class Meta:
        model = MoyenTransport
        fields = [
            "id", "type", "immatriculation", "marque", "modele", "capacite",
            "statut", "ville_actuelle", "chauffeur_actuel", "chauffeur_nom",
            "operator", "operator_nom", "derniere_maintenance", "documents_expirant_bientot",
        ]

    def get_chauffeur_nom(self, obj):
        if obj.chauffeur_actuel:
            return obj.chauffeur_actuel.user.get_full_name()
        return None

    def get_derniere_maintenance(self, obj):
        derniere = obj.maintenances.order_by("-date_intervention").first()
        if derniere:
            return {
                "type": derniere.get_type_maintenance_display(),
                "date": derniere.date_intervention,
                "prochaine_echeance": derniere.prochaine_echeance,
            }
        return None

    def get_documents_expirant_bientot(self, obj):
        docs = [d for d in obj.documents.all() if d.expire_bientot or d.est_expire]
        return [
            {"type": d.get_type_document_display(), "date_expiration": d.date_expiration, "expire": d.est_expire}
            for d in docs
        ]
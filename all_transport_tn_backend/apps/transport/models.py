"""
MOYEN_TRANSPORT (id, type, capacite, statut) — cf. rapport section 2.3.2 (MLD).
"""
from django.db import models

from apps.core.constants import VehicleType, TransportStatus, TUNISIA_GOVERNORATES
from apps.core.models import BaseModel
from apps.core.validators import validate_seat_count


class MoyenTransport(BaseModel):
    """
    Véhicule/mode de transport exploité par un organisme
    (bus, louage, train, taxi). Rattaché à un OperatorProfile
    pour savoir qui gère ce moyen de transport.
    """
    type = models.CharField(
        max_length=20, choices=VehicleType.choices, verbose_name="Type de transport",
    )
    capacite = models.PositiveIntegerField(
        validators=[validate_seat_count], verbose_name="Capacité (places)",
    )
    statut = models.CharField(
        max_length=20, choices=TransportStatus.choices,
        default=TransportStatus.EN_SERVICE, verbose_name="Statut",
    )

    # Extension utile non explicite dans le MLD simplifié mais nécessaire
    # pour rattacher le véhicule à son exploitant (acteur "responsable
    # de l'organisme de transport", cf. rapport section 1.2).
    operator = models.ForeignKey(
        "users.OperatorProfile", on_delete=models.CASCADE,
        related_name="moyens_transport", verbose_name="Organisme exploitant",
    )
    chauffeur_actuel = models.ForeignKey(
        "users.DriverProfile", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="vehicules_conduits",
        verbose_name="Chauffeur actuellement affecté",
        help_text="Chauffeur autorisé à envoyer la position GPS de ce véhicule.",
    )
    ville_actuelle = models.CharField(
        max_length=50, choices=[(g, g) for g in TUNISIA_GOVERNORATES],
        null=True, blank=True, verbose_name="Ville actuelle",
        help_text="Mise à jour manuellement par le chauffeur/opérateur, ou via le trajet en cours.",
    )
    immatriculation = models.CharField(
        max_length=20, unique=True, null=True, blank=True,
        verbose_name="Immatriculation",
    )
    marque = models.CharField(max_length=50, blank=True, verbose_name="Marque")
    modele = models.CharField(max_length=50, blank=True, verbose_name="Modèle")

    class Meta:
        verbose_name = "Moyen de transport"
        verbose_name_plural = "Moyens de transport"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["statut"]),  # cf. rapport 2.3.3 : index sur moyen_transport.statut
        ]

    def __str__(self):
        return f"{self.get_type_display()} — {self.immatriculation or self.id} ({self.get_statut_display()})"

    @property
    def is_disponible(self):
        return self.statut == TransportStatus.EN_SERVICE

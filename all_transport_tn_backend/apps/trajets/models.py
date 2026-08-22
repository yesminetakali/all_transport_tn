"""
TRAJET (id, depart, arrivee, duree, distance, cout, etat, #id_moyen_transport)
cf. rapport section 2.3.2 (MLD).

`depart` et `arrivee` combinent lieu + horaire, éclatés ici en deux champs
chacun (lieu + datetime) pour rester dans une base relationnelle propre,
tout en gardant la cohérence via clean().
"""
from django.db import models
from django.core.exceptions import ValidationError

from apps.core.constants import TripStatus, TUNISIA_GOVERNORATES
from apps.core.models import BaseModelWithSoftDelete
from apps.core.validators import (
    validate_positive_amount,
    validate_service_hours,
    validate_trip_time_range,
)
from apps.transport.models import MoyenTransport


class Trajet(BaseModelWithSoftDelete):
    """
    Un trajet planifié pour un moyen de transport donné, entre un lieu
    de départ et un lieu d'arrivée, à des horaires précis.
    """
    depart_lieu = models.CharField(
        max_length=50, choices=[(g, g) for g in TUNISIA_GOVERNORATES],
        verbose_name="Lieu de départ",
    )
    depart_datetime = models.DateTimeField(verbose_name="Date et heure de départ")

    arrivee_lieu = models.CharField(
        max_length=50, choices=[(g, g) for g in TUNISIA_GOVERNORATES],
        verbose_name="Lieu d'arrivée",
    )
    arrivee_datetime = models.DateTimeField(verbose_name="Date et heure d'arrivée")

    duree = models.DurationField(
        null=True, blank=True, editable=False,
        verbose_name="Durée", help_text="Calculée automatiquement à partir des horaires.",
    )
    distance = models.DecimalField(
        max_digits=7, decimal_places=2, verbose_name="Distance (km)",
    )
    cout = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[validate_positive_amount],
        verbose_name="Coût (TND)",
    )
    etat = models.CharField(
        max_length=20, choices=TripStatus.choices,
        default=TripStatus.SCHEDULED, verbose_name="État",
    )
    moyen_transport = models.ForeignKey(
        MoyenTransport, on_delete=models.CASCADE, related_name="trajets",
        verbose_name="Moyen de transport",
    )
    places_disponibles = models.PositiveIntegerField(
        verbose_name="Places disponibles",
        help_text="Initialisé à la capacité du moyen de transport, décrémenté à chaque réservation.",
    )

    class Meta:
        verbose_name = "Trajet"
        verbose_name_plural = "Trajets"
        ordering = ["depart_datetime"]
        indexes = [
            models.Index(fields=["etat"]),  # cf. rapport 2.3.3 : index sur trajet.statut
            models.Index(fields=["depart_datetime"]),
            models.Index(fields=["depart_lieu", "arrivee_lieu"]),
        ]

    def __str__(self):
        return f"{self.depart_lieu} → {self.arrivee_lieu} ({self.depart_datetime:%d/%m/%Y %H:%M})"

    def clean(self):
        validate_trip_time_range(self.depart_datetime, self.arrivee_datetime)
        validate_service_hours(self.depart_datetime)
        validate_service_hours(self.arrivee_datetime)

        if self.depart_lieu == self.arrivee_lieu:
            raise ValidationError(
                {"arrivee_lieu": "Le lieu d'arrivée doit être différent du lieu de départ."}
            )

        if self.moyen_transport_id and self.places_disponibles is not None:
            if self.places_disponibles > self.moyen_transport.capacite:
                raise ValidationError(
                    {"places_disponibles": "Ne peut pas dépasser la capacité du moyen de transport."}
                )

    def save(self, *args, **kwargs):
        # Durée calculée automatiquement pour garantir la cohérence avec les horaires.
        if self.depart_datetime and self.arrivee_datetime:
            self.duree = self.arrivee_datetime - self.depart_datetime

        # À la création, initialise les places disponibles sur la capacité du véhicule.
        if self._state.adding and self.places_disponibles is None and self.moyen_transport_id:
            self.places_disponibles = self.moyen_transport.capacite

        super().save(*args, **kwargs)

    @property
    def is_complet(self):
        return self.places_disponibles <= 0
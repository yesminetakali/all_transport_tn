"""
POSITION_GPS (id, latitude, longitude, date_heure, #id_moyen_transport)
cf. rapport section 2.3.2 (MLD).

Table à forte volumétrie (un moyen de transport envoie sa position toutes
les X secondes) — pas de soft-delete ici, et pagination par curseur
recommandée côté vues (cf. apps.core.pagination.TimestampCursorPagination).
"""
from django.db import models

from apps.core.models import UUIDModel
from apps.core.validators import validate_latitude, validate_longitude
from apps.transport.models import MoyenTransport


class PositionGPS(UUIDModel):
    """
    Position GPS ponctuelle d'un moyen de transport, horodatée.
    Pas de `updated_at` : chaque position est un point figé dans le temps,
    jamais modifié après création (append-only).
    """
    moyen_transport = models.ForeignKey(
        MoyenTransport, on_delete=models.CASCADE,
        related_name="positions_gps", verbose_name="Moyen de transport",
    )
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, validators=[validate_latitude],
        verbose_name="Latitude",
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, validators=[validate_longitude],
        verbose_name="Longitude",
    )
    date_heure = models.DateTimeField(auto_now_add=True, verbose_name="Date et heure")

    class Meta:
        verbose_name = "Position GPS"
        verbose_name_plural = "Positions GPS"
        ordering = ["-date_heure"]
        indexes = [
            models.Index(fields=["moyen_transport", "-date_heure"]),
            models.Index(fields=["date_heure"]),
        ]

    def __str__(self):
        return f"{self.moyen_transport} @ ({self.latitude}, {self.longitude}) — {self.date_heure:%d/%m/%Y %H:%M:%S}"
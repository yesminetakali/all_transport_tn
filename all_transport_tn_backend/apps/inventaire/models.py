"""
Module inventaire/maintenance de la flotte : historique d'entretien et
documents administratifs (assurance, visite technique) des véhicules.
"""
from django.db import models

from apps.core.constants import TypeMaintenance, TypeDocumentVehicule
from apps.core.models import BaseModel
from apps.core.validators import validate_positive_amount
from apps.transport.models import MoyenTransport


class Maintenance(BaseModel):
    """Une intervention de maintenance/entretien sur un véhicule."""
    moyen_transport = models.ForeignKey(
        MoyenTransport, on_delete=models.CASCADE,
        related_name="maintenances", verbose_name="Véhicule",
    )
    type_maintenance = models.CharField(
        max_length=20, choices=TypeMaintenance.choices, verbose_name="Type",
    )
    date_intervention = models.DateField(verbose_name="Date d'intervention")
    kilometrage = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="Kilométrage au moment de l'intervention",
    )
    cout = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[validate_positive_amount],
        verbose_name="Coût (TND)",
    )
    description = models.TextField(blank=True, verbose_name="Description")
    prochaine_echeance = models.DateField(
        null=True, blank=True, verbose_name="Prochaine échéance",
    )

    class Meta:
        verbose_name = "Maintenance"
        verbose_name_plural = "Maintenances"
        ordering = ["-date_intervention"]
        indexes = [models.Index(fields=["moyen_transport", "-date_intervention"])]

    def __str__(self):
        return f"{self.get_type_maintenance_display()} — {self.moyen_transport} ({self.date_intervention})"


class DocumentVehicule(BaseModel):
    """Document administratif rattaché à un véhicule (assurance, visite technique...)."""
    moyen_transport = models.ForeignKey(
        MoyenTransport, on_delete=models.CASCADE,
        related_name="documents", verbose_name="Véhicule",
    )
    type_document = models.CharField(
        max_length=20, choices=TypeDocumentVehicule.choices, verbose_name="Type de document",
    )
    date_expiration = models.DateField(verbose_name="Date d'expiration")
    fichier = models.FileField(
        upload_to="documents_vehicules/", null=True, blank=True, verbose_name="Fichier scanné",
    )
    numero_reference = models.CharField(
        max_length=50, blank=True, verbose_name="Numéro de référence (police d'assurance, etc.)",
    )

    class Meta:
        verbose_name = "Document véhicule"
        verbose_name_plural = "Documents véhicules"
        ordering = ["date_expiration"]
        indexes = [models.Index(fields=["date_expiration"])]

    def __str__(self):
        return f"{self.get_type_document_display()} — {self.moyen_transport} (exp: {self.date_expiration})"

    @property
    def est_expire(self):
        from django.utils import timezone
        return self.date_expiration < timezone.now().date()

    @property
    def expire_bientot(self):
        from django.utils import timezone
        from datetime import timedelta
        return timezone.now().date() <= self.date_expiration <= timezone.now().date() + timedelta(days=30)
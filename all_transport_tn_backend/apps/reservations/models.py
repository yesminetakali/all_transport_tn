"""
RESERVATION (id, nombre_places, statut, #id_utilisateur, #id_trajet)
+ PAIEMENT (référencé via paiement.id_reservation dans les index du rapport)
cf. rapport section 2.3.2 (MLD) et 2.3.3 (index).
"""
import uuid

from django.conf import settings as django_settings
from django.core.exceptions import ValidationError
from django.db import models, transaction

from apps.core.constants import (
    ReservationStatus,
    TripStatus,
    MethodePaiement,
    PaiementStatus,
)
from apps.core.models import BaseModelWithSoftDelete, BaseModel
from apps.core.validators import validate_cancellation_deadline, validate_positive_amount
from apps.trajets.models import Trajet


class Reservation(BaseModelWithSoftDelete):
    user = models.ForeignKey(
        django_settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="reservations", verbose_name="Utilisateur",
    )
    trajet = models.ForeignKey(
        Trajet, on_delete=models.CASCADE,
        related_name="reservations", verbose_name="Trajet",
    )
    nombre_places = models.PositiveIntegerField(verbose_name="Nombre de places")
    statut = models.CharField(
        max_length=20, choices=ReservationStatus.choices,
        default=ReservationStatus.PENDING, verbose_name="Statut",
    )

    class Meta:
        verbose_name = "Réservation"
        verbose_name_plural = "Réservations"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["statut"]),
        ]

    def __str__(self):
        return f"{self.user.email} — {self.trajet} ({self.nombre_places} place(s))"

    def clean(self):
        if self.nombre_places < 1:
            raise ValidationError({"nombre_places": "Le nombre de places doit être au moins 1."})
        if self.trajet.etat != TripStatus.SCHEDULED:
            raise ValidationError("Ce trajet n'est plus ouvert à la réservation.")
        if self.trajet.places_disponibles < self.nombre_places:
            raise ValidationError(
                {"nombre_places": "Nombre de places demandé supérieur aux places disponibles."}
            )

    @transaction.atomic
    def save(self, *args, **kwargs):
        is_new = self._state.adding
        super().save(*args, **kwargs)
        if is_new:
            # Réservation des places dès la création (avant paiement) pour
            # éviter le double-booking pendant que le paiement est en cours.
            Trajet.objects.filter(pk=self.trajet_id).update(
                places_disponibles=models.F("places_disponibles") - self.nombre_places
            )

    @transaction.atomic
    def cancel(self):
        """Annule la réservation et restitue les places au trajet."""
        validate_cancellation_deadline(self.trajet.depart_datetime)
        if self.statut == ReservationStatus.CANCELLED:
            return
        self.statut = ReservationStatus.CANCELLED
        self.save(update_fields=["statut"])
        Trajet.objects.filter(pk=self.trajet_id).update(
            places_disponibles=models.F("places_disponibles") + self.nombre_places
        )

    @transaction.atomic
    def confirm(self):
        """Confirme la réservation (appelé après paiement réussi)."""
        self.statut = ReservationStatus.CONFIRMED
        self.save(update_fields=["statut"])


class Paiement(BaseModel):
    """
    Paiement simulé (aucune vraie passerelle bancaire) — cf. rapport,
    acteur secondaire "module de paiement (simulé)".

    Trois façons de finaliser un paiement :
      - marquer_reussi()        : simulation manuelle réussie
      - marquer_echoue()        : simulation manuelle échouée
      - payer_avec_abonnement() : vérifie l'abonnement actif de
                                   l'utilisateur et confirme directement
                                   si valide (cf. rapport 2.1 : abonnement
                                   utilisable comme moyen de paiement)
    """
    reservation = models.OneToOneField(
        Reservation, on_delete=models.CASCADE, related_name="paiement",
    )
    montant = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[validate_positive_amount],
        verbose_name="Montant",
    )
    methode = models.CharField(
        max_length=20, choices=MethodePaiement.choices, verbose_name="Méthode de paiement",
    )
    statut = models.CharField(
        max_length=20, choices=PaiementStatus.choices,
        default=PaiementStatus.PENDING, verbose_name="Statut",
    )
    reference_transaction = models.CharField(
        max_length=40, unique=True, null=True, blank=True,
        verbose_name="Référence de transaction (simulée)",
    )

    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["reservation"]),  # cf. rapport : index paiement.id_reservation
            models.Index(fields=["statut"]),
        ]

    def __str__(self):
        return f"Paiement {self.get_statut_display()} — {self.montant} TND ({self.reservation})"

    @transaction.atomic
    def marquer_reussi(self):
        self.statut = PaiementStatus.REUSSI
        self.reference_transaction = f"SIM-{uuid.uuid4().hex[:12].upper()}"
        self.save(update_fields=["statut", "reference_transaction"])
        self.reservation.confirm()

    @transaction.atomic
    def marquer_echoue(self):
        self.statut = PaiementStatus.ECHOUE
        self.save(update_fields=["statut"])
        self.reservation.cancel()

    @transaction.atomic
    def payer_avec_abonnement(self):
        """
        Paiement via abonnement actif : pas de simulation manuelle requise,
        la validité est vérifiée puis le paiement est confirmé directement.
        """
        subscription = self.reservation.user.active_subscription
        if subscription is None:
            raise ValidationError(
                "Aucun abonnement valide trouvé pour ce compte. "
                "Impossible de payer via abonnement."
            )
        self.methode = MethodePaiement.ABONNEMENT
        self.statut = PaiementStatus.REUSSI
        self.reference_transaction = f"ABO-{str(subscription.id).replace('-', '')[:10].upper()}"
        self.save(update_fields=["methode", "statut", "reference_transaction"])
        self.reservation.confirm()
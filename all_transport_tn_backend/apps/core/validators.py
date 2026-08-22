"""
Reusable field validators for models and serializers.
"""
import re
from datetime import time, timedelta

from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.core.constants import PHONE_REGEX_TN, TUNISIA_GOVERNORATES

# ---------------------------------------------------------------------------
# Identité / contact
# ---------------------------------------------------------------------------

CIN_REGEX_TN = r"^\d{8}$"


def validate_tn_phone_number(value):
    """Numéro tunisien : préfixe +216 optionnel, puis 8 chiffres commençant
    par 2, 4, 5 ou 9 (préfixes mobiles)."""
    if not re.match(PHONE_REGEX_TN, value):
        raise ValidationError(
            _("%(value)s n'est pas un numéro de téléphone tunisien valide."),
            params={"value": value},
        )


def validate_cin(value):
    """
    Carte d'Identité Nationale tunisienne : exactement 8 chiffres.
    N'effectue pas de vérification de la clé de contrôle (non publique),
    seulement le format.
    """
    if value is None:
        raise ValidationError(_("Le numéro de CIN est requis."))

    value = str(value).strip()

    if not re.match(CIN_REGEX_TN, value):
        raise ValidationError(
            _("%(value)s n'est pas un numéro de CIN valide (8 chiffres attendus)."),
            params={"value": value},
        )

    if len(set(value)) == 1:
        raise ValidationError(_("Le numéro de CIN saisi n'est pas valide."))


def validate_governorate(value):
    if value not in TUNISIA_GOVERNORATES:
        raise ValidationError(
            _("%(value)s n'est pas un gouvernorat tunisien reconnu."),
            params={"value": value},
        )


# ---------------------------------------------------------------------------
# Montants / géolocalisation
# ---------------------------------------------------------------------------

def validate_positive_amount(value):
    if value is None or value <= 0:
        raise ValidationError(_("Le montant doit être strictement positif."))


def validate_latitude(value):
    if value is None or not (-90 <= float(value) <= 90):
        raise ValidationError(_("Latitude invalide (doit être entre -90 et 90)."))


def validate_longitude(value):
    if value is None or not (-180 <= float(value) <= 180):
        raise ValidationError(_("Longitude invalide (doit être entre -180 et 180)."))


def validate_seat_count(value):
    if value is None or value < 0:
        raise ValidationError(_("Le nombre de places ne peut pas être négatif."))


# ---------------------------------------------------------------------------
# Règles temporelles
# ---------------------------------------------------------------------------

SERVICE_OPENING_HOUR = time(5, 0)
SERVICE_CLOSING_HOUR = time(23, 0)
MAX_TRIP_DURATION = timedelta(hours=12)


def validate_future_datetime(value):
    """La date doit être strictement dans le futur."""
    if value is None:
        raise ValidationError(_("La date est requise."))
    if value <= timezone.now():
        raise ValidationError(_("La date doit être dans le futur."))


def validate_service_hours(value, opening=SERVICE_OPENING_HOUR, closing=SERVICE_CLOSING_HOUR):
    """
    Vérifie qu'une heure (datetime ou time) tombe dans les horaires de
    service (ex : pas de départ de trajet programmé à 3h du matin).
    """
    if value is None:
        raise ValidationError(_("L'heure est requise."))

    check_time = value.time() if hasattr(value, "time") else value

    if not (opening <= check_time <= closing):
        raise ValidationError(
            _("L'heure doit être comprise entre %(opening)s et %(closing)s."),
            params={"opening": opening.strftime("%H:%M"), "closing": closing.strftime("%H:%M")},
        )


def validate_trip_time_range(depart_datetime, arrivee_datetime, max_duration=MAX_TRIP_DURATION):
    """
    Vérifie la cohérence entre une heure de départ et une heure d'arrivée :
    - l'arrivée doit être après le départ
    - la durée totale ne doit pas dépasser un seuil raisonnable
    """
    if depart_datetime is None or arrivee_datetime is None:
        raise ValidationError(_("Les dates de départ et d'arrivée sont requises."))

    if arrivee_datetime <= depart_datetime:
        raise ValidationError(_("La date d'arrivée doit être postérieure à la date de départ."))

    duration = arrivee_datetime - depart_datetime
    if duration > max_duration:
        hours = int(max_duration.total_seconds() // 3600)
        raise ValidationError(
            _("La durée du trajet ne peut pas dépasser %(hours)d heures."),
            params={"hours": hours},
        )


def validate_cancellation_deadline(depart_datetime, min_before=timedelta(hours=1)):
    """
    Vérifie qu'une réservation peut encore être annulée (ex : annulation
    impossible moins d'une heure avant le départ).
    """
    if depart_datetime is None:
        raise ValidationError(_("La date de départ est requise."))

    now = timezone.now()
    if depart_datetime - now < min_before:
        hours = min_before.total_seconds() / 3600
        raise ValidationError(
            _("L'annulation n'est plus possible moins de %(hours)s heure(s) avant le départ."),
            params={"hours": hours},
        )
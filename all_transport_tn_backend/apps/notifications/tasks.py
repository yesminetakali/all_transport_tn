"""
Tâches Celery attendues par config/settings/base.py :
CELERY_BEAT_SCHEDULE référence déjà ces 3 noms de tâches.
"""
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.utils import timezone

from apps.core.constants import NotificationType, TripStatus, ReservationStatus
from apps.notifications.models import Notification, AlertRule
from apps.trajets.models import Trajet


@shared_task
def check_alert_rules():
    """
    Vérifie les règles d'alerte actives. Implémentation actuelle :
    pour chaque trajet passé à l'état "retardé" sans notification déjà
    envoyée, crée une notification pour chaque passager ayant une
    réservation confirmée sur ce trajet.
    """
    if not AlertRule.objects.filter(is_active=True, type_notification=NotificationType.TRIP_UPDATE).exists():
        return "Aucune règle d'alerte active pour les mises à jour de trajet."

    trajets_retardes = Trajet.objects.filter(etat=TripStatus.DELAYED)
    count = 0

    for trajet in trajets_retardes:
        deja_notifie = Notification.objects.filter(
            type=NotificationType.TRIP_UPDATE, reference_id=trajet.id,
        ).exists()
        if deja_notifie:
            continue

        reservations = trajet.reservations.filter(statut=ReservationStatus.CONFIRMED)
        for reservation in reservations:
            Notification.objects.create(
                user=reservation.user,
                type=NotificationType.TRIP_UPDATE,
                titre="Trajet retardé",
                message=f"Votre trajet {trajet.depart_lieu} → {trajet.arrivee_lieu} "
                        f"du {trajet.depart_datetime:%d/%m/%Y %H:%M} est retardé.",
                reference_id=trajet.id,
            )
            count += 1

    AlertRule.objects.filter(is_active=True).update(derniere_execution=timezone.now())
    return f"{count} notification(s) créée(s) pour trajets retardés."


@shared_task
def send_pending_notifications():
    """
    Envoie (simulation : marque comme envoyées) toutes les notifications
    en attente. Un vrai envoi email/SMS/push serait branché ici plus tard.
    """
    pending = Notification.objects.filter(is_sent=False)
    count = pending.count()
    pending.update(is_sent=True, sent_at=timezone.now())
    return f"{count} notification(s) envoyée(s)."


@shared_task
def clean_old_notifications():
    """Supprime les notifications lues de plus de 90 jours."""
    retention_days = getattr(settings, "SCAN_HISTORY_RETENTION_DAYS", 90)
    seuil = timezone.now() - timedelta(days=int(retention_days))
    deleted, _ = Notification.objects.filter(is_read=True, created_at__lt=seuil).delete()
    return f"{deleted} ancienne(s) notification(s) supprimée(s)."
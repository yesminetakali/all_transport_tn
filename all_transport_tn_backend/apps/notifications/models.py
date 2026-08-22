"""
Notifications utilisateur (mise à jour trajet, réservation, promo, système)
+ règles d'alerte simples pour détecter automatiquement les événements
à notifier (ex: trajet retardé) — alimente les tâches Celery Beat déjà
déclarées dans config/settings/base.py (CELERY_BEAT_SCHEDULE).
"""
from django.conf import settings as django_settings
from django.db import models

from apps.core.constants import NotificationType
from apps.core.models import BaseModel


class Notification(BaseModel):
    """Une notification destinée à un utilisateur précis."""
    user = models.ForeignKey(
        django_settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="notifications", verbose_name="Destinataire",
    )
    type = models.CharField(
        max_length=20, choices=NotificationType.choices, verbose_name="Type",
    )
    titre = models.CharField(max_length=150, verbose_name="Titre")
    message = models.TextField(verbose_name="Message")
    is_read = models.BooleanField(default=False, verbose_name="Lue")
    is_sent = models.BooleanField(
        default=False, verbose_name="Envoyée",
        help_text="True une fois traitée par la tâche send_pending_notifications.",
    )
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name="Envoyée le")

    # Référence générique optionnelle vers l'objet source (trajet, réservation...)
    reference_id = models.UUIDField(null=True, blank=True, verbose_name="ID de référence")

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_read"]),
            models.Index(fields=["is_sent"]),
        ]

    def __str__(self):
        return f"[{self.get_type_display()}] {self.titre} → {self.user.email}"

    def marquer_lue(self):
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=["is_read"])


class AlertRule(BaseModel):
    """
    Règle simple activable/désactivable par un admin, vérifiée
    périodiquement par la tâche check_alert_rules (ex: notifier tous
    les passagers si un trajet passe à l'état "retardé").
    """
    nom = models.CharField(max_length=100, verbose_name="Nom de la règle")
    type_notification = models.CharField(
        max_length=20, choices=NotificationType.choices, verbose_name="Type de notification déclenchée",
    )
    is_active = models.BooleanField(default=True, verbose_name="Active")
    derniere_execution = models.DateTimeField(null=True, blank=True, verbose_name="Dernière exécution")

    class Meta:
        verbose_name = "Règle d'alerte"
        verbose_name_plural = "Règles d'alerte"
        ordering = ["nom"]

    def __str__(self):
        return f"{self.nom} ({'active' if self.is_active else 'inactive'})"
"""
Tâches Celery pour l'inventaire : alerte documents sur le point d'expirer.
"""
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.core.constants import NotificationType
from apps.notifications.models import Notification
from apps.inventaire.models import DocumentVehicule


@shared_task
def check_documents_expirant():
    seuil = timezone.now().date() + timedelta(days=30)
    documents = DocumentVehicule.objects.filter(
        date_expiration__lte=seuil,
    ).select_related("moyen_transport__operator__user")
    count = 0
    for doc in documents:
        deja_alerte = Notification.objects.filter(
            type=NotificationType.SYSTEM, reference_id=doc.id,
            created_at__gte=timezone.now() - timedelta(days=7),
        ).exists()
        if deja_alerte:
            continue
        Notification.objects.create(
            user=doc.moyen_transport.operator.user,
            type=NotificationType.SYSTEM,
            titre="Document expirant bientôt",
            message=f"{doc.get_type_document_display()} du véhicule "
                    f"{doc.moyen_transport.immatriculation} expire le {doc.date_expiration}.",
            reference_id=doc.id,
        )
        count += 1
    return f"{count} alerte(s) de document expirant créée(s)."
from django.core.management.base import BaseCommand, CommandError
from apps.core.constants import NotificationType, UserRole
from apps.users.models import CustomUser
from apps.notifications.models import Notification


class Command(BaseCommand):
    help = "Crée des notifications de démonstration (nécessite des passagers existants)."

    def handle(self, *args, **options):
        passengers = list(CustomUser.objects.filter(role=UserRole.PASSENGER)[:3])
        if not passengers:
            raise CommandError("Aucun passager trouvé. Lance d'abord 'seed_passengers'.")

        for passenger in passengers:
            Notification.objects.get_or_create(
                user=passenger, type=NotificationType.SYSTEM,
                titre="Bienvenue sur all_transport_tn",
                defaults=dict(
                    message="Merci de rejoindre notre plateforme de réservation de transport.",
                    is_read=False,
                ),
            )
            self.stdout.write(self.style.SUCCESS(f"✔ Notification créée pour : {passenger.email}"))
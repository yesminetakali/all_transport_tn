from datetime import date, timedelta

from django.core.management.base import BaseCommand, CommandError
from apps.core.constants import SubscriptionType, SubscriptionStatus, UserRole
from apps.users.models import CustomUser, Subscription


class Command(BaseCommand):
    help = "Crée des abonnements de démonstration (nécessite des passagers existants)."

    def handle(self, *args, **options):
        passengers = list(CustomUser.objects.filter(role=UserRole.PASSENGER)[:2])
        if not passengers:
            raise CommandError("Aucun passager trouvé. Lance d'abord 'seed_passengers'.")

        for passenger in passengers:
            Subscription.objects.get_or_create(
                user=passenger, type=SubscriptionType.MENSUEL,
                defaults=dict(
                    status=SubscriptionStatus.ACTIVE,
                    date_debut=date.today(),
                    date_fin=date.today() + timedelta(days=30),
                    montant=60,
                ),
            )
            self.stdout.write(self.style.SUCCESS(f"✔ Abonnement créé pour : {passenger.email}"))
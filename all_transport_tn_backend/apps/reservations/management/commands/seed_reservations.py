from django.core.management.base import BaseCommand, CommandError
from apps.core.constants import UserRole, ReservationStatus, MethodePaiement, PaiementStatus
from apps.users.models import CustomUser
from apps.trajets.models import Trajet
from apps.reservations.models import Reservation, Paiement


class Command(BaseCommand):
    help = "Crée des réservations + paiements de démonstration."

    def handle(self, *args, **options):
        passengers = list(CustomUser.objects.filter(role=UserRole.PASSENGER)[:4])
        trajets = list(Trajet.objects.all())
        if not passengers:
            raise CommandError("Aucun passager trouvé. Lance d'abord 'seed_passengers'.")
        if not trajets:
            raise CommandError("Aucun trajet trouvé. Lance d'abord 'seed_trajets'.")

        for i, passenger in enumerate(passengers):
            trajet = trajets[i % len(trajets)]
            if trajet.places_disponibles < 2:
                continue
            reservation, created = Reservation.objects.get_or_create(
                user=passenger, trajet=trajet,
                defaults=dict(nombre_places=2, statut=ReservationStatus.PENDING),
            )
            if created and not hasattr(reservation, "paiement"):
                paiement = Paiement.objects.create(
                    reservation=reservation, montant=trajet.cout * 2,
                    methode=MethodePaiement.CARTE, statut=PaiementStatus.PENDING,
                )
                if i % 2 == 0:
                    paiement.marquer_reussi()
            self.stdout.write(self.style.SUCCESS(f"✔ Réservation créée pour : {passenger.email}"))
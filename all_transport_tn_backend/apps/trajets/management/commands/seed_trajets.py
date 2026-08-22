from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.core.constants import TripStatus
from apps.trajets.models import Trajet
from apps.transport.models import MoyenTransport


class Command(BaseCommand):
    help = "Crée des trajets de démonstration (nécessite des véhicules existants)."

    def handle(self, *args, **options):
        vehicules = list(MoyenTransport.objects.all())
        if not vehicules:
            raise CommandError("Aucun véhicule trouvé. Lance d'abord 'seed_vehicules'.")

        now = timezone.now()
        data = [
            ("Tunis", "Sfax", 270, 25.5, 3),
            ("Tunis", "Sousse", 140, 15.0, 2),
            ("Sfax", "Gabès", 100, 12.0, 1),
            ("Sousse", "Monastir", 30, 5.0, 1),
            ("Tunis", "Bizerte", 65, 8.5, 1),
        ]
        for i, (depart, arrivee, distance, cout, duree_h) in enumerate(data):
            depart_dt = now + timedelta(days=i + 1, hours=8)
            arrivee_dt = depart_dt + timedelta(hours=duree_h)
            vehicule = vehicules[i % len(vehicules)]
            Trajet.objects.get_or_create(
                depart_lieu=depart, arrivee_lieu=arrivee,
                depart_datetime=depart_dt, arrivee_datetime=arrivee_dt,
                moyen_transport=vehicule,
                defaults=dict(
                    distance=distance, cout=cout, etat=TripStatus.SCHEDULED,
                    places_disponibles=vehicule.capacite,
                ),
            )
            self.stdout.write(self.style.SUCCESS(f"✔ Trajet créé : {depart} → {arrivee}"))
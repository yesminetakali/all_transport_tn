from datetime import date, timedelta

from django.core.management.base import BaseCommand, CommandError
from apps.core.constants import TypeMaintenance, TypeDocumentVehicule
from apps.transport.models import MoyenTransport
from apps.inventaire.models import Maintenance, DocumentVehicule


class Command(BaseCommand):
    help = "Crée maintenance + documents de démonstration (nécessite des véhicules existants)."

    def handle(self, *args, **options):
        vehicules = list(MoyenTransport.objects.all())
        if not vehicules:
            raise CommandError("Aucun véhicule trouvé. Lance d'abord 'seed_vehicules'.")

        for i, vehicule in enumerate(vehicules):
            Maintenance.objects.get_or_create(
                moyen_transport=vehicule, type_maintenance=TypeMaintenance.VIDANGE,
                date_intervention=date.today() - timedelta(days=30),
                defaults=dict(
                    cout=80, kilometrage=45000 + i * 1000,
                    description="Vidange complète + filtre à huile",
                    prochaine_echeance=date.today() + timedelta(days=60),
                ),
            )
            DocumentVehicule.objects.get_or_create(
                moyen_transport=vehicule, type_document=TypeDocumentVehicule.ASSURANCE,
                defaults=dict(
                    date_expiration=date.today() + timedelta(days=15 if i == 0 else 200),
                    numero_reference=f"ASS-2026-{1000 + i}",
                ),
            )
            DocumentVehicule.objects.get_or_create(
                moyen_transport=vehicule, type_document=TypeDocumentVehicule.VISITE_TECHNIQUE,
                defaults=dict(
                    date_expiration=date.today() + timedelta(days=180),
                    numero_reference=f"VT-2026-{2000 + i}",
                ),
            )
            self.stdout.write(self.style.SUCCESS(f"✔ Maintenance + documents créés pour : {vehicule.immatriculation}"))
from django.core.management.base import BaseCommand, CommandError
from apps.core.constants import VehicleType, TransportStatus
from apps.transport.models import MoyenTransport
from apps.users.models import OperatorProfile, DriverProfile


class Command(BaseCommand):
    help = "Crée des véhicules de démonstration (nécessite opérateurs et chauffeurs existants)."

    def handle(self, *args, **options):
        operators = list(OperatorProfile.objects.all())
        drivers = list(DriverProfile.objects.all())
        if not operators:
            raise CommandError("Aucun opérateur trouvé. Lance d'abord 'seed_operators'.")
        if not drivers:
            raise CommandError("Aucun chauffeur trouvé. Lance d'abord 'seed_drivers'.")

        data = [
            (VehicleType.BUS, 50, "123 TUN 1001", "Mercedes", "Citaro", "Tunis"),
            (VehicleType.BUS, 45, "123 TUN 1002", "Volvo", "9700", "Sfax"),
            (VehicleType.LOUAGE, 8, "456 TUN 2001", "Peugeot", "Boxer", "Sousse"),
            (VehicleType.LOUAGE, 8, "456 TUN 2002", "Renault", "Master", "Nabeul"),
            (VehicleType.TAXI, 4, "789 TUN 3001", "Toyota", "Corolla", "Tunis"),
        ]
        for i, (vtype, capacite, immat, marque, modele, ville) in enumerate(data):
            MoyenTransport.objects.get_or_create(
                immatriculation=immat,
                defaults=dict(
                    type=vtype, capacite=capacite, statut=TransportStatus.EN_SERVICE,
                    operator=operators[i % len(operators)], marque=marque, modele=modele,
                    chauffeur_actuel=drivers[i % len(drivers)], ville_actuelle=ville,
                ),
            )
            self.stdout.write(self.style.SUCCESS(f"✔ Véhicule créé : {immat}"))
from datetime import date, timedelta

from django.core.management.base import BaseCommand, CommandError
from apps.core.constants import UserRole
from apps.users.models import CustomUser, DriverProfile, OperatorProfile


class Command(BaseCommand):
    help = "Crée des chauffeurs de démonstration (nécessite des opérateurs existants)."

    def handle(self, *args, **options):
        operators = list(OperatorProfile.objects.all())
        if not operators:
            raise CommandError("Aucun opérateur trouvé. Lance d'abord 'seed_operators'.")

        data = [
            ("chauffeur1@example.com", "+21625000001", "20000001", "Karim", "Trabelsi", "PERMIS-001"),
            ("chauffeur2@example.com", "+21625000002", "20000002", "Sami", "Ben Ali", "PERMIS-002"),
            ("chauffeur3@example.com", "+21625000003", "20000003", "Nizar", "Gharbi", "PERMIS-003"),
        ]
        for i, (email, phone, cin, fn, ln, license_num) in enumerate(data):
            user, _ = CustomUser.objects.get_or_create(
                email=email,
                defaults=dict(first_name=fn, last_name=ln, phone=phone, cin=cin,
                               role=UserRole.DRIVER, is_verified=True),
            )
            user.set_password("Pass123!")
            user.save()
            DriverProfile.objects.get_or_create(
                user=user,
                defaults=dict(
                    license_number=license_num,
                    license_expiry=date.today() + timedelta(days=365 * 2),
                    years_of_experience=5 + i, is_available=True,
                    operator=operators[i % len(operators)],
                ),
            )
            self.stdout.write(self.style.SUCCESS(f"✔ Chauffeur créé : {email}"))
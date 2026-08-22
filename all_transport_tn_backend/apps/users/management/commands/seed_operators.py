from django.core.management.base import BaseCommand
from apps.core.constants import UserRole, OrganisationType
from apps.users.models import CustomUser, OperatorProfile


class Command(BaseCommand):
    help = "Crée des opérateurs de démonstration."

    def handle(self, *args, **options):
        data = [
            ("op1@example.com", "+21622000001", "10000001", "Transtu", OrganisationType.TRANSTU),
            ("op2@example.com", "+21622000002", "10000002", "Louage Sfax Express", OrganisationType.LOUAGE),
        ]
        for email, phone, cin, org_name, org_type in data:
            user, _ = CustomUser.objects.get_or_create(
                email=email,
                defaults=dict(first_name="Responsable", last_name=org_name, phone=phone,
                               cin=cin, role=UserRole.OPERATOR, is_verified=True),
            )
            user.set_password("Pass123!")
            user.save()
            OperatorProfile.objects.get_or_create(
                user=user,
                defaults=dict(organisation_name=org_name, organisation_type=org_type,
                               is_verified_operator=True),
            )
            self.stdout.write(self.style.SUCCESS(f"✔ Opérateur créé : {email}"))
"""
Commande de management pour créer rapidement un compte administrateur
en développement.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError

from apps.core.constants import UserRole
from apps.users.models import CustomUser


class Command(BaseCommand):
    help = "Crée rapidement un compte administrateur (superuser) pour all_transport_tn."

    def add_arguments(self, parser):
        parser.add_argument("--email", default="admin@alltransporttn.tn")
        parser.add_argument("--password", default="Admin123!")
        parser.add_argument("--phone", default="+21620000000")
        parser.add_argument("--cin", default="00000001")
        parser.add_argument("--first-name", default="Super")
        parser.add_argument("--last-name", default="Admin")
        parser.add_argument("--noinput", action="store_true")

    def handle(self, *args, **options):
        email = options["email"]
        password = options["password"]
        phone = options["phone"]
        cin = options["cin"]
        first_name = options["first_name"]
        last_name = options["last_name"]

        if CustomUser.objects.filter(email=email).exists():
            raise CommandError(f"Un utilisateur avec l'email '{email}' existe déjà.")

        if not options["noinput"]:
            self.stdout.write(self.style.WARNING("Création d'un compte administrateur :"))
            self.stdout.write(f"  Email : {email}")
            confirm = input("Continuer ? [O/n] ")
            if confirm.lower() not in ("o", "oui", "y", "yes", ""):
                self.stdout.write(self.style.ERROR("Annulé."))
                return

        try:
            user = CustomUser.objects.create_superuser(
                email=email,
                password=password,
                phone=phone,
                cin=cin,
                first_name=first_name,
                last_name=last_name,
                role=UserRole.ADMIN,
            )
        except IntegrityError as exc:
            raise CommandError(f"Erreur lors de la création : {exc}")

        self.stdout.write(
            self.style.SUCCESS(f"✔ Compte administrateur créé : {user.email} (id={user.id})")
        )
        self.stdout.write(self.style.WARNING(f"  Mot de passe : {password}"))


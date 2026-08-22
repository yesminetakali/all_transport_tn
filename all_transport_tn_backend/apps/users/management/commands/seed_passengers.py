from django.core.management.base import BaseCommand
from apps.core.constants import UserRole
from apps.users.models import CustomUser


class Command(BaseCommand):
    help = "Crée des passagers de démonstration."

    def handle(self, *args, **options):
        data = [
            ("passager1@example.com", "+21620100001", "30000001", "Amira", "Ben Salah", "Tunis"),
            ("passager2@example.com", "+21620100002", "30000002", "Youssef", "Cherni", "Sfax"),
            ("passager3@example.com", "+21620100003", "30000003", "Salma", "Jendoubi", "Sousse"),
            ("passager4@example.com", "+21620100004", "30000004", "Mehdi", "Riahi", "Nabeul"),
            ("passager5@example.com", "+21620100005", "30000005", "Ines", "Fekih", "Bizerte"),
        ]
        for email, phone, cin, fn, ln, gov in data:
            user, _ = CustomUser.objects.get_or_create(
                email=email,
                defaults=dict(first_name=fn, last_name=ln, phone=phone, cin=cin,
                               role=UserRole.PASSENGER, governorate=gov, is_verified=True),
            )
            user.set_password("Pass123!")
            user.save()
            self.stdout.write(self.style.SUCCESS(f"✔ Passager créé : {email}"))
"""
Signal handlers for the users app.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.core.constants import UserRole
from apps.users.models import CustomUser


@receiver(post_save, sender=CustomUser)
def sync_driver_profile(sender, instance, created, **kwargs):
    """Point d'extension : notifications de bienvenue, etc."""
    if created and instance.role == UserRole.PASSENGER:
        pass
"""
Custom user model for all_transport_tn.
Un seul modèle User couvre passager / chauffeur / opérateur / admin
via le champ `role`. DriverProfile, OperatorProfile et Subscription
complètent le modèle selon le MLD défini en section 2.3.2 du rapport.
"""
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.core.constants import (
    UserRole,
    TUNISIA_GOVERNORATES,
    SubscriptionType,
    SubscriptionStatus,
    OrganisationType,
)
from apps.core.models import TimeStampedModel, UUIDModel, BaseModel
from apps.core.validators import (
    validate_cin,
    validate_tn_phone_number,
    validate_positive_amount,
)
from apps.users.managers import CustomUserManager


class CustomUser(AbstractUser, UUIDModel, TimeStampedModel):
    """Utilisateur unique pour toute la plateforme."""
    username = None
    email = models.EmailField(_("adresse email"), unique=True)

    phone = models.CharField(
        max_length=20, unique=True,
        validators=[validate_tn_phone_number], verbose_name="Téléphone",
    )
    cin = models.CharField(
        max_length=8, unique=True,
        validators=[validate_cin], verbose_name="CIN",
        help_text="Numéro de Carte d'Identité Nationale (8 chiffres).",
    )
    role = models.CharField(
        max_length=20, choices=UserRole.choices,
        default=UserRole.PASSENGER, verbose_name="Rôle",
    )
    governorate = models.CharField(
        max_length=50, choices=[(g, g) for g in TUNISIA_GOVERNORATES],
        null=True, blank=True, verbose_name="Gouvernorat",
    )
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date de naissance")
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True, verbose_name="Photo de profil")
    is_verified = models.BooleanField(default=False, verbose_name="Compte vérifié")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name", "phone", "cin"]

    objects = CustomUserManager()

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    @property
    def is_admin(self):
        return self.role == UserRole.ADMIN

    @property
    def is_driver(self):
        return self.role == UserRole.DRIVER

    @property
    def is_passenger(self):
        return self.role == UserRole.PASSENGER

    @property
    def is_operator(self):
        return self.role == UserRole.OPERATOR

    @property
    def active_subscription(self):
        today = timezone.now().date()
        return self.subscriptions.filter(
            status=SubscriptionStatus.ACTIVE,
            date_debut__lte=today,
            date_fin__gte=today,
        ).first()


class DriverProfile(UUIDModel, TimeStampedModel):
    """Infos complémentaires spécifiques aux chauffeurs."""
    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE,
        related_name="driver_profile",
        limit_choices_to={"role": UserRole.DRIVER},
    )
    license_number = models.CharField(max_length=30, unique=True, verbose_name="N° permis de conduire")
    license_expiry = models.DateField(verbose_name="Date d'expiration du permis")
    years_of_experience = models.PositiveIntegerField(default=0, verbose_name="Années d'expérience")
    is_available = models.BooleanField(default=True, verbose_name="Disponible")
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0, verbose_name="Note moyenne")
    operator = models.ForeignKey(
        "users.OperatorProfile", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="drivers",
        verbose_name="Organisme rattaché",
    )

    class Meta:
        verbose_name = "Profil chauffeur"
        verbose_name_plural = "Profils chauffeurs"

    def __str__(self):
        return f"Chauffeur: {self.user.get_full_name()}"


class OperatorProfile(UUIDModel, TimeStampedModel):
    """Profil du responsable d'un organisme de transport."""
    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE,
        related_name="operator_profile",
        limit_choices_to={"role": UserRole.OPERATOR},
    )
    organisation_name = models.CharField(max_length=150, verbose_name="Nom de l'organisme")
    organisation_type = models.CharField(
        max_length=20, choices=OrganisationType.choices, verbose_name="Type d'organisme",
    )
    matricule_fiscal = models.CharField(
        max_length=20, unique=True, null=True, blank=True,
        verbose_name="Matricule fiscal",
    )
    is_verified_operator = models.BooleanField(
        default=False, verbose_name="Organisme vérifié",
        help_text="Vérifié manuellement par un admin avant d'autoriser la publication de trajets.",
    )

    class Meta:
        verbose_name = "Profil opérateur"
        verbose_name_plural = "Profils opérateurs"

    def __str__(self):
        return f"{self.organisation_name} ({self.get_organisation_type_display()})"


class Subscription(BaseModel):
    """Abonnement utilisateur — cf. MLD section 2.3.2 du rapport."""
    user = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name="subscriptions",
    )
    type = models.CharField(max_length=20, choices=SubscriptionType.choices, verbose_name="Type d'abonnement")
    status = models.CharField(
        max_length=20, choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.PENDING, verbose_name="Statut",
    )
    date_debut = models.DateField(verbose_name="Date de début")
    date_fin = models.DateField(verbose_name="Date de fin")
    montant = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[validate_positive_amount],
        verbose_name="Montant payé",
    )

    class Meta:
        verbose_name = "Abonnement"
        verbose_name_plural = "Abonnements"
        ordering = ["-date_debut"]

    def __str__(self):
        return f"{self.user.email} — {self.get_type_display()} ({self.get_status_display()})"

    @property
    def is_valid(self):
        today = timezone.now().date()
        return self.status == SubscriptionStatus.ACTIVE and self.date_debut <= today <= self.date_fin

    def clean(self):
        if self.date_fin <= self.date_debut:
            raise ValidationError({"date_fin": "La date de fin doit être postérieure à la date de début."})
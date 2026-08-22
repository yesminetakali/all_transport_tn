"""
Global constants and choice enums shared across all_transport_tn apps.
"""
from django.db import models


class UserRole(models.TextChoices):
    ADMIN = "admin", "Administrateur"
    DRIVER = "driver", "Chauffeur"
    PASSENGER = "passenger", "Passager"
    OPERATOR = "operator", "Opérateur"


class TripStatus(models.TextChoices):
    SCHEDULED = "scheduled", "Programmé"
    ONGOING = "ongoing", "En cours"
    COMPLETED = "completed", "Terminé"
    CANCELLED = "cancelled", "Annulé"
    DELAYED = "delayed", "Retardé"


class ReservationStatus(models.TextChoices):
    PENDING = "pending", "En attente"
    CONFIRMED = "confirmed", "Confirmée"
    CANCELLED = "cancelled", "Annulée"
    COMPLETED = "completed", "Terminée"
    REFUNDED = "refunded", "Remboursée"


class NotificationType(models.TextChoices):
    TRIP_UPDATE = "trip_update", "Mise à jour trajet"
    RESERVATION = "reservation", "Réservation"
    PROMOTION = "promotion", "Promotion"
    SYSTEM = "system", "Système"


class VehicleType(models.TextChoices):
    BUS = "bus", "Bus"
    LOUAGE = "louage", "Louage"
    TRAIN = "train", "Train"
    TAXI = "taxi", "Taxi"


class SubscriptionType(models.TextChoices):
    MENSUEL = "mensuel", "Mensuel"
    TRIMESTRIEL = "trimestriel", "Trimestriel"
    ANNUEL = "annuel", "Annuel"
    ETUDIANT = "etudiant", "Étudiant"


class SubscriptionStatus(models.TextChoices):
    PENDING = "pending", "En attente"
    ACTIVE = "active", "Actif"
    EXPIRED = "expired", "Expiré"
    CANCELLED = "cancelled", "Annulé"


class OrganisationType(models.TextChoices):
    TRANSTU = "transtu", "Transtu"
    SNCFT = "sncft", "SNCFT"
    LOUAGE = "louage", "Société de louage"
    PRIVATE = "private", "Opérateur privé"


TUNISIA_GOVERNORATES = [
    "Ariana", "Béja", "Ben Arous", "Bizerte", "Gabès", "Gafsa",
    "Jendouba", "Kairouan", "Kasserine", "Kébili", "Kef", "Mahdia",
    "Manouba", "Médenine", "Monastir", "Nabeul", "Sfax", "Sidi Bouzid",
    "Siliana", "Sousse", "Tataouine", "Tozeur", "Tunis", "Zaghouan",
]

PHONE_REGEX_TN = r"^(\+216)?[2459]\d{7}$"

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
class TransportStatus(models.TextChoices):
    EN_SERVICE = "en_service", "En service"
    HORS_SERVICE = "hors_service", "Hors service"
    MAINTENANCE = "maintenance", "En maintenance"
class MethodePaiement(models.TextChoices):
    CARTE = "carte", "Carte bancaire"
    ESPECES = "especes", "Espèces (au guichet)"
    CREDIT_TELEPHONIQUE = "credit_tel", "Crédit téléphonique"
class PaiementStatus(models.TextChoices):
    PENDING = "pending", "En attente"
    REUSSI = "reussi", "Réussi"
    ECHOUE = "echoue", "Échoué"
class MethodePaiement(models.TextChoices):
    CARTE = "carte", "Carte bancaire"
    ESPECES = "especes", "Espèces (au guichet)"
    CREDIT_TELEPHONIQUE = "credit_tel", "Crédit téléphonique"
    ABONNEMENT = "abonnement", "Abonnement"
class TypeMaintenance(models.TextChoices):
    VIDANGE = "vidange", "Vidange"
    PNEUS = "pneus", "Pneus"
    FREINS = "freins", "Freins"
    REVISION = "revision", "Révision générale"
    REPARATION = "reparation", "Réparation"
    AUTRE = "autre", "Autre"


class TypeDocumentVehicule(models.TextChoices):
    ASSURANCE = "assurance", "Assurance"
    VISITE_TECHNIQUE = "visite_technique", "Visite technique"
    CARTE_GRISE = "carte_grise", "Carte grise"
    AUTRE = "autre", "Autre"



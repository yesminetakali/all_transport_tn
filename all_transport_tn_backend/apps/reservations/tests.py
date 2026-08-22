from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status

from apps.core.constants import UserRole, VehicleType, OrganisationType, MethodePaiement
from apps.users.models import CustomUser, OperatorProfile
from apps.transport.models import MoyenTransport
from apps.trajets.models import Trajet
from apps.reservations.models import Reservation, Paiement


class ReservationPaiementTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        op_user = CustomUser.objects.create_user(
            email="op@example.com", password="Pass123!", first_name="Sami", last_name="B",
            phone="+21622000002", cin="11114444", role=UserRole.OPERATOR,
        )
        operator = OperatorProfile.objects.create(
            user=op_user, organisation_name="Transtu",
            organisation_type=OrganisationType.TRANSTU, is_verified_operator=True,
        )
        bus = MoyenTransport.objects.create(type=VehicleType.BUS, capacite=40, operator=operator)
        depart = timezone.now() + timedelta(days=1, hours=8)
        self.trajet = Trajet.objects.create(
            depart_lieu="Tunis", depart_datetime=depart,
            arrivee_lieu="Sfax", arrivee_datetime=depart + timedelta(hours=3),
            distance=270, cout=25, moyen_transport=bus,
        )
        self.passenger = CustomUser.objects.create_user(
            email="passager@example.com", password="Pass123!", first_name="Amira", last_name="B",
            phone="+21622000003", cin="11115555",
        )

    def test_reservation_decrements_places(self):
        self.client.force_authenticate(user=self.passenger)
        payload = {"trajet": str(self.trajet.id), "nombre_places": 2}
        response = self.client.post(reverse("v1:reservations:reservation-list"), payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.trajet.refresh_from_db()
        self.assertEqual(self.trajet.places_disponibles, 38)

    def test_paiement_reussi_confirms_reservation(self):
        reservation = Reservation.objects.create(user=self.passenger, trajet=self.trajet, nombre_places=1)
        paiement = Paiement.objects.create(
            reservation=reservation, montant=25, methode=MethodePaiement.CARTE,
        )
        self.client.force_authenticate(user=self.passenger)
        url = reverse("v1:reservations:paiement-confirmer", kwargs={"pk": paiement.id})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        reservation.refresh_from_db()
        self.assertEqual(reservation.statut, "confirmed")

    def test_paiement_echoue_restores_places(self):
        reservation = Reservation.objects.create(user=self.passenger, trajet=self.trajet, nombre_places=3)
        self.trajet.refresh_from_db()
        places_avant = self.trajet.places_disponibles

        paiement = Paiement.objects.create(
            reservation=reservation, montant=75, methode=MethodePaiement.ESPECES,
        )
        self.client.force_authenticate(user=self.passenger)
        url = reverse("v1:reservations:paiement-echouer", kwargs={"pk": paiement.id})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.trajet.refresh_from_db()
        self.assertEqual(self.trajet.places_disponibles, places_avant + 3)
    def test_paiement_via_abonnement_invalide_rejete(self):
        """Sans abonnement actif, le paiement par abonnement doit échouer."""
        reservation = Reservation.objects.create(user=self.passenger, trajet=self.trajet, nombre_places=1)
        paiement = Paiement.objects.create(
            reservation=reservation, montant=25, methode="carte",  # créé avec autre méthode d'abord
        )
        self.client.force_authenticate(user=self.passenger)
        url = reverse("v1:reservations:paiement-payer-abonnement", kwargs={"pk": paiement.id})
        response = self.client.post(url)
        self.assertEqual(response.data["success"], False)

    def test_paiement_via_abonnement_valide_confirme(self):
        from datetime import date
        from apps.users.models import Subscription
        from apps.core.constants import SubscriptionType, SubscriptionStatus

        Subscription.objects.create(
            user=self.passenger, type=SubscriptionType.MENSUEL,
            status=SubscriptionStatus.ACTIVE,
            date_debut=date.today(), date_fin=date.today() + timedelta(days=30),
            montant=50,
        )
        reservation = Reservation.objects.create(user=self.passenger, trajet=self.trajet, nombre_places=1)
        paiement = Paiement.objects.create(
            reservation=reservation, montant=25, methode="carte",
        )
        self.client.force_authenticate(user=self.passenger)
        url = reverse("v1:reservations:paiement-payer-abonnement", kwargs={"pk": paiement.id})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        reservation.refresh_from_db()
        self.assertEqual(reservation.statut, "confirmed")
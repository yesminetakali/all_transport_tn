from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status

from apps.core.constants import UserRole, VehicleType, OrganisationType
from apps.users.models import CustomUser, OperatorProfile
from apps.transport.models import MoyenTransport
from apps.trajets.models import Trajet


class TrajetTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.operator_user = CustomUser.objects.create_user(
            email="op@example.com", password="Pass123!",
            first_name="Sami", last_name="Ben Ali",
            phone="+21622000001", cin="11113333", role=UserRole.OPERATOR,
        )
        self.operator_profile = OperatorProfile.objects.create(
            user=self.operator_user, organisation_name="Transtu",
            organisation_type=OrganisationType.TRANSTU, is_verified_operator=True,
        )
        self.bus = MoyenTransport.objects.create(
            type=VehicleType.BUS, capacite=40, operator=self.operator_profile,
        )

    def test_create_trajet_valid(self):
        self.client.force_authenticate(user=self.operator_user)
        depart = timezone.now() + timedelta(days=1, hours=8)
        arrivee = depart + timedelta(hours=3)
        payload = {
            "depart_lieu": "Tunis", "depart_datetime": depart.isoformat(),
            "arrivee_lieu": "Sfax", "arrivee_datetime": arrivee.isoformat(),
            "distance": 270, "cout": 25.5, "moyen_transport": str(self.bus.id),
        }
        response = self.client.post(reverse("v1:trajets:trajet-list"), payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        trajet = Trajet.objects.get(id=response.data["data"]["id"])
        self.assertEqual(trajet.places_disponibles, 40)

    def test_same_departure_arrival_rejected(self):
        self.client.force_authenticate(user=self.operator_user)
        depart = timezone.now() + timedelta(days=1, hours=8)
        arrivee = depart + timedelta(hours=3)
        payload = {
            "depart_lieu": "Tunis", "depart_datetime": depart.isoformat(),
            "arrivee_lieu": "Tunis", "arrivee_datetime": arrivee.isoformat(),
            "distance": 270, "cout": 25.5, "moyen_transport": str(self.bus.id),
        }
        response = self.client.post(reverse("v1:trajets:trajet-list"), payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
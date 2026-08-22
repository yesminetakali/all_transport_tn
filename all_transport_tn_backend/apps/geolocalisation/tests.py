from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from apps.core.constants import UserRole, VehicleType, OrganisationType
from apps.users.models import CustomUser, OperatorProfile
from apps.transport.models import MoyenTransport
from apps.geolocalisation.models import PositionGPS


class PositionGPSTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.op_user = CustomUser.objects.create_user(
            email="op@example.com", password="Pass123!", first_name="Sami", last_name="B",
            phone="+21622000004", cin="11116666", role=UserRole.OPERATOR,
        )
        self.operator = OperatorProfile.objects.create(
            user=self.op_user, organisation_name="Transtu",
            organisation_type=OrganisationType.TRANSTU, is_verified_operator=True,
        )
        self.bus = MoyenTransport.objects.create(
            type=VehicleType.BUS, capacite=40, operator=self.operator,
        )

    def test_operator_can_publish_position(self):
        self.client.force_authenticate(user=self.op_user)
        payload = {"moyen_transport": str(self.bus.id), "latitude": 36.8065, "longitude": 10.1815}
        response = self.client.post(reverse("v1:geolocalisation:position-gps-list"), payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(PositionGPS.objects.filter(moyen_transport=self.bus).exists())

    def test_invalid_latitude_rejected(self):
        self.client.force_authenticate(user=self.op_user)
        payload = {"moyen_transport": str(self.bus.id), "latitude": 200, "longitude": 10.1815}
        response = self.client.post(reverse("v1:geolocalisation:position-gps-list"), payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_dernieres_positions_endpoint(self):
        PositionGPS.objects.create(moyen_transport=self.bus, latitude=36.8065, longitude=10.1815)
        self.client.force_authenticate(user=self.op_user)
        response = self.client.get(reverse("v1:geolocalisation:position-gps-dernieres-positions"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]), 1)
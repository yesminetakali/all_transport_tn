from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from apps.core.constants import UserRole, VehicleType, OrganisationType
from apps.users.models import CustomUser, OperatorProfile
from apps.transport.models import MoyenTransport


class MoyenTransportTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.operator_user = CustomUser.objects.create_user(
            email="operateur@example.com", password="Pass123!",
            first_name="Sami", last_name="Ben Ali",
            phone="+21622000000", cin="11112222", role=UserRole.OPERATOR,
        )
        self.operator_profile = OperatorProfile.objects.create(
            user=self.operator_user,
            organisation_name="Transtu",
            organisation_type=OrganisationType.TRANSTU,
            is_verified_operator=True,
        )

    def test_create_moyen_transport_as_operator(self):
        self.client.force_authenticate(user=self.operator_user)
        payload = {
            "type": VehicleType.BUS,
            "capacite": 50,
            "statut": "en_service",
            "operator": str(self.operator_profile.id),
            "immatriculation": "123 TUN 4567",
        }
        response = self.client.post(reverse("v1:transport:moyen-transport-list"), payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(MoyenTransport.objects.filter(immatriculation="123 TUN 4567").exists())

    def test_unverified_operator_cannot_create(self):
        self.operator_profile.is_verified_operator = False
        self.operator_profile.save()
        self.client.force_authenticate(user=self.operator_user)
        payload = {
            "type": VehicleType.LOUAGE, "capacite": 8, "statut": "en_service",
            "operator": str(self.operator_profile.id),
        }
        response = self.client.post(reverse("v1:transport:moyen-transport-list"), payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
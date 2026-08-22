"""
Views for registration, authentication, and profile management.
"""
from rest_framework import generics, permissions, viewsets
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from apps.core.responses import APIResponse
from apps.core.permissions import IsAdmin, IsSelfOrAdmin, IsSelfOrAdminOrOperatorReadOnly 
from apps.core.pagination import StandardResultsPagination
from apps.core.mixins import APIResponseMixin

from apps.users.models import CustomUser, DriverProfile, OperatorProfile
from apps.users.serializers import (
    RegisterSerializer,
    DriverRegisterSerializer,
    OperatorRegisterSerializer,
    UserSerializer,
    ProfileUpdateSerializer,
    ChangePasswordSerializer,
    DriverProfileSerializer,
    OperatorProfileSerializer,
    SubscriptionSerializer,
)


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Ajoute les infos utilisateur dans le payload du JWT."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class LoginView(TokenObtainPairView):
    """POST /api/v1/users/login/  -> {access, refresh, user}"""
    serializer_class = EmailTokenObtainPairSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


class LogoutView(APIView):
    """POST /api/v1/users/logout/ — blackliste le refresh token fourni."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return APIResponse.error(message="Le champ 'refresh' est requis.")
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError:
            return APIResponse.error(message="Token invalide ou déjà expiré.")
        return APIResponse.success(message="Déconnexion réussie.")


class RegisterView(generics.CreateAPIView):
    """POST /api/v1/users/register/  (passager)"""
    queryset = CustomUser.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return APIResponse.created(
            data=UserSerializer(user).data, message="Inscription réussie.",
        )


class DriverRegisterView(RegisterView):
    """POST /api/v1/users/register/driver/"""
    serializer_class = DriverRegisterSerializer


class OperatorRegisterView(RegisterView):
    """POST /api/v1/users/register/operator/"""
    serializer_class = OperatorRegisterSerializer


class MeView(APIView):
    """GET / PATCH  /api/v1/users/me/"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return APIResponse.success(data=UserSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return APIResponse.success(
            data=UserSerializer(request.user).data, message="Profil mis à jour avec succès.",
        )


SUBSCRIPTION_PLANS = {
    "mensuel": {"duree_jours": 30, "montant": 60},
    "trimestriel": {"duree_jours": 90, "montant": 150},
    "annuel": {"duree_jours": 365, "montant": 350},
    "etudiant": {"duree_jours": 30, "montant": 30},
}


class MySubscriptionsView(APIView):
    """
    GET  /api/v1/users/me/subscriptions/       — liste mes abonnements
    POST /api/v1/users/me/subscriptions/       — acheter un abonnement (simulé)
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        subs = request.user.subscriptions.all()
        return APIResponse.success(data=SubscriptionSerializer(subs, many=True).data)

    def post(self, request):
        from datetime import timedelta
        from django.utils import timezone
        from apps.core.constants import SubscriptionStatus
        from apps.users.models import Subscription

        type_abonnement = request.data.get("type")
        plan = SUBSCRIPTION_PLANS.get(type_abonnement)
        if not plan:
            return APIResponse.error(
                message=f"Type d'abonnement invalide. Choix possibles : {list(SUBSCRIPTION_PLANS.keys())}"
            )

        today = timezone.now().date()
        subscription = Subscription.objects.create(
            user=request.user,
            type=type_abonnement,
            status=SubscriptionStatus.ACTIVE,
            date_debut=today,
            date_fin=today + timedelta(days=plan["duree_jours"]),
            montant=plan["montant"],
        )
        return APIResponse.created(
            data=SubscriptionSerializer(subscription).data,
            message="Abonnement souscrit avec succès.",
        )

class ChangePasswordView(APIView):
    """POST /api/v1/users/me/change-password/"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        return APIResponse.success(message="Mot de passe modifié avec succès.")


class UserViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """/api/v1/users/ (admin only)"""
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [IsAdmin]
    filterset_fields = ["role", "is_verified", "is_active", "governorate"]
    search_fields = ["email", "phone", "cin", "first_name", "last_name"]


class DriverProfileViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """/api/v1/users/drivers/"""
    queryset = DriverProfile.objects.select_related("user", "operator").all()
    serializer_class = DriverProfileSerializer
    pagination_class = StandardResultsPagination
    filterset_fields = ["is_available"]
    search_fields = ["user__email", "license_number"]

    def get_permissions(self):
        return [permissions.IsAuthenticated()]
    
class OperatorProfileViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """/api/v1/users/operators/"""
    queryset = OperatorProfile.objects.select_related("user").all()
    serializer_class = OperatorProfileSerializer
    pagination_class = StandardResultsPagination
    permission_classes = [permissions.IsAuthenticated, IsSelfOrAdmin]
    filterset_fields = ["organisation_type", "is_verified_operator"]
    search_fields = ["organisation_name", "user__email", "matricule_fiscal"]

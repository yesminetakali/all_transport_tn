from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.views import (
    LoginView,
    LogoutView,
    RegisterView,
    DriverRegisterView,
    OperatorRegisterView,
    MeView,
    MySubscriptionsView,
    ChangePasswordView,
    UserViewSet,
    DriverProfileViewSet,
    OperatorProfileViewSet,
)

app_name = "users"

router = DefaultRouter()
router.register("drivers", DriverProfileViewSet, basename="driver-profile")
router.register("operators", OperatorProfileViewSet, basename="operator-profile")
router.register("", UserViewSet, basename="user")

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("login/refresh/", TokenRefreshView.as_view(), name="login-refresh"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("register/", RegisterView.as_view(), name="register"),
    path("register/driver/", DriverRegisterView.as_view(), name="register-driver"),
    path("register/operator/", OperatorRegisterView.as_view(), name="register-operator"),
    path("me/", MeView.as_view(), name="me"),
    path("me/subscriptions/", MySubscriptionsView.as_view(), name="my-subscriptions"),
    path("me/change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("", include(router.urls)),
]
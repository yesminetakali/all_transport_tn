from rest_framework.routers import DefaultRouter

from apps.reservations.views import ReservationViewSet, PaiementViewSet

app_name = "reservations"

router = DefaultRouter()
router.register("paiements", PaiementViewSet, basename="paiement")
router.register("", ReservationViewSet, basename="reservation")

urlpatterns = router.urls
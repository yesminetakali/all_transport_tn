from rest_framework.routers import DefaultRouter

from apps.inventaire.views import FicheVehiculeViewSet, MaintenanceViewSet, DocumentVehiculeViewSet

app_name = "inventaire"

router = DefaultRouter()
router.register("vehicules", FicheVehiculeViewSet, basename="fiche-vehicule")
router.register("maintenances", MaintenanceViewSet, basename="maintenance")
router.register("documents", DocumentVehiculeViewSet, basename="document-vehicule")

urlpatterns = router.urls
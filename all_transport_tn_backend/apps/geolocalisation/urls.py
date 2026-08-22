from rest_framework.routers import DefaultRouter

from apps.geolocalisation.views import PositionGPSViewSet

app_name = "geolocalisation"

router = DefaultRouter()
router.register("positions", PositionGPSViewSet, basename="position-gps")

urlpatterns = router.urls
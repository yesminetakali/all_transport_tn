from rest_framework.routers import DefaultRouter

from apps.trajets.views import TrajetViewSet

app_name = "trajets"

router = DefaultRouter()
router.register("", TrajetViewSet, basename="trajet")

urlpatterns = router.urls
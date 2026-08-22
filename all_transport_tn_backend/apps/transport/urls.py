from rest_framework.routers import DefaultRouter

from apps.transport.views import MoyenTransportViewSet

app_name = "transport"

router = DefaultRouter()
router.register("", MoyenTransportViewSet, basename="moyen-transport")

urlpatterns = router.urls
from rest_framework.routers import DefaultRouter

from apps.notifications.views import NotificationViewSet, AlertRuleViewSet

app_name = "notifications"

router = DefaultRouter()
router.register("regles-alerte", AlertRuleViewSet, basename="alert-rule")
router.register("", NotificationViewSet, basename="notification")

urlpatterns = router.urls
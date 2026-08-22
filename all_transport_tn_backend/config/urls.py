from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    path("api/v1/users/", include("apps.users.urls")),
    path("api/v1/moyens-transport/", include(("apps.transport.urls", "transport"), namespace="transport")),
    path("api/v1/trajets/", include(("apps.trajets.urls", "trajets"), namespace="trajets")),
    path("api/v1/reservations/", include(("apps.reservations.urls", "reservations"), namespace="reservations")),
    path("api/v1/geolocalisation/", include(("apps.geolocalisation.urls", "geolocalisation"), namespace="geolocalisation")),
    path("api/v1/notifications/", include(("apps.notifications.urls", "notifications"), namespace="notifications")),
    path("api/v1/inventaire/", include(("apps.inventaire.urls", "inventaire"), namespace="inventaire")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    try:
        import debug_toolbar
        urlpatterns = [path("__debug__/", include(debug_toolbar.urls))] + urlpatterns
    except ImportError:
        pass
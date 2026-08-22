from django.contrib import admin

from apps.geolocalisation.models import PositionGPS


@admin.register(PositionGPS)
class PositionGPSAdmin(admin.ModelAdmin):
    list_display = ["moyen_transport", "latitude", "longitude", "date_heure"]
    list_filter = ["moyen_transport"]
    search_fields = ["moyen_transport__immatriculation"]
    readonly_fields = ["id", "date_heure"]
    date_hierarchy = "date_heure"
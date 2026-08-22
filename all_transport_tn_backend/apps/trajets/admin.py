from django.contrib import admin

from apps.trajets.models import Trajet


@admin.register(Trajet)
class TrajetAdmin(admin.ModelAdmin):
    list_display = [
        "depart_lieu", "arrivee_lieu", "depart_datetime", "etat",
        "cout", "places_disponibles", "moyen_transport",
    ]
    list_filter = ["etat", "depart_lieu", "arrivee_lieu"]
    search_fields = ["depart_lieu", "arrivee_lieu", "moyen_transport__immatriculation"]
    readonly_fields = ["id", "duree", "created_at", "updated_at"]

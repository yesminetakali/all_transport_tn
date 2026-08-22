from django.contrib import admin

from apps.inventaire.models import Maintenance, DocumentVehicule


@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    list_display = ["moyen_transport", "type_maintenance", "date_intervention", "cout", "prochaine_echeance"]
    list_filter = ["type_maintenance"]
    search_fields = ["moyen_transport__immatriculation"]
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(DocumentVehicule)
class DocumentVehiculeAdmin(admin.ModelAdmin):
    list_display = ["moyen_transport", "type_document", "date_expiration"]
    list_filter = ["type_document"]
    search_fields = ["moyen_transport__immatriculation", "numero_reference"]
    readonly_fields = ["id", "created_at", "updated_at"]
    date_hierarchy = "date_expiration"
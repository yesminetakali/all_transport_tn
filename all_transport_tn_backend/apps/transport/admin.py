from django.contrib import admin

from apps.transport.models import MoyenTransport


@admin.register(MoyenTransport)
class MoyenTransportAdmin(admin.ModelAdmin):
    list_display = ["type", "immatriculation", "capacite", "statut", "operator"]
    list_filter = ["type", "statut"]
    search_fields = ["immatriculation", "marque", "modele", "operator__organisation_name"]
    readonly_fields = ["id", "created_at", "updated_at"]
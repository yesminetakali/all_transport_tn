from django.contrib import admin

from apps.reservations.models import Reservation, Paiement


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ["user", "trajet", "nombre_places", "statut", "created_at"]
    list_filter = ["statut"]
    search_fields = ["user__email", "trajet__depart_lieu", "trajet__arrivee_lieu"]
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ["reservation", "montant", "methode", "statut", "reference_transaction"]
    list_filter = ["methode", "statut"]
    search_fields = ["reservation__user__email", "reference_transaction"]
    readonly_fields = ["id", "reference_transaction", "created_at", "updated_at"]
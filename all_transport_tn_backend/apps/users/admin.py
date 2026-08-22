from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.users.models import CustomUser, DriverProfile, OperatorProfile, Subscription


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    ordering = ["-date_joined"]
    list_display = ["email", "first_name", "last_name", "phone", "role", "is_verified", "is_active"]
    list_filter = ["role", "is_verified", "is_active", "governorate"]
    search_fields = ["email", "phone", "cin", "first_name", "last_name"]
    readonly_fields = ["id", "created_at", "updated_at", "last_login", "date_joined"]

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Informations personnelles", {
            "fields": ("first_name", "last_name", "phone", "cin", "date_of_birth", "avatar", "governorate")
        }),
        ("Rôle & statut", {"fields": ("role", "is_verified", "is_active", "is_staff", "is_superuser")}),
        ("Permissions", {"fields": ("groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login", "date_joined", "created_at", "updated_at")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "phone", "cin", "first_name", "last_name", "role", "password1", "password2"),
        }),
    )


@admin.register(DriverProfile)
class DriverProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "license_number", "license_expiry", "operator", "is_available", "rating"]
    list_filter = ["is_available"]
    search_fields = ["user__email", "user__phone", "license_number"]
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(OperatorProfile)
class OperatorProfileAdmin(admin.ModelAdmin):
    list_display = ["organisation_name", "organisation_type", "user", "is_verified_operator"]
    list_filter = ["organisation_type", "is_verified_operator"]
    search_fields = ["organisation_name", "user__email", "matricule_fiscal"]
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ["user", "type", "status", "date_debut", "date_fin", "montant"]
    list_filter = ["type", "status"]
    search_fields = ["user__email", "user__phone"]
    readonly_fields = ["id", "created_at", "updated_at"]
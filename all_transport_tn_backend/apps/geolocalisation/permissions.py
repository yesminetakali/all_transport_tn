from rest_framework import permissions

from apps.core.constants import UserRole


class CanPublishPosition(permissions.BasePermission):
    """
    Lecture : tout utilisateur authentifié (pour suivre son trajet réservé).
    Écriture : uniquement le chauffeur actuellement affecté au véhicule,
    l'opérateur propriétaire, ou un admin.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.is_driver or request.user.is_operator or request.user.is_admin)
        )

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        user = request.user
        if getattr(user, "role", None) == UserRole.ADMIN:
            return True

        moyen_transport = obj.moyen_transport

        # Le chauffeur actuellement affecté à ce véhicule précisément
        if (
            hasattr(user, "driver_profile")
            and moyen_transport.chauffeur_actuel_id == user.driver_profile.id
        ):
            return True

        # L'opérateur propriétaire de l'organisme
        if moyen_transport.operator.user == user:
            return True

        return False
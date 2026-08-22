from rest_framework import permissions

from apps.core.constants import UserRole


class IsOwnerOrAdmin(permissions.BasePermission):
    """Un utilisateur ne voit/modifie que ses propres réservations."""

    def has_object_permission(self, request, view, obj):
        if getattr(request.user, "role", None) == UserRole.ADMIN:
            return True
        owner = getattr(obj, "user", None) or getattr(obj.reservation, "user", None)
        return owner == request.user
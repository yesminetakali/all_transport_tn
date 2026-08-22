from rest_framework import permissions

from apps.core.constants import UserRole


class IsOwnerOperatorOrReadOnly(permissions.BasePermission):
    """Seul l'opérateur propriétaire du moyen de transport (ou un admin)
    peut créer/modifier un trajet."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.is_operator or request.user.is_admin)
        )

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if getattr(request.user, "role", None) == UserRole.ADMIN:
            return True
        return obj.moyen_transport.operator.user == request.user
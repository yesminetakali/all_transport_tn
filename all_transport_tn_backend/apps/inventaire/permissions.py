from rest_framework import permissions

from apps.core.constants import UserRole


class IsOperatorOwnerOrAdmin(permissions.BasePermission):
    """Seul l'opérateur propriétaire (via le véhicule/pièce) ou un admin peut modifier."""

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
        operator = getattr(obj, "operator", None) or getattr(
            getattr(obj, "moyen_transport", None), "operator", None
        ) or getattr(getattr(obj, "piece", None), "operator", None)
        return operator and operator.user == request.user
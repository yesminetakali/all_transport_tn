"""
Seul l'opérateur propriétaire (ou un admin) peut modifier/supprimer
son propre moyen de transport.
"""
from rest_framework import permissions

from apps.core.constants import UserRole


class IsOwnerOperatorOrReadOnly(permissions.BasePermission):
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
        return obj.operator.user == request.user
from rest_framework import permissions

from apps.core.constants import UserRole


class IsOwnerOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if getattr(request.user, "role", None) == UserRole.ADMIN:
            return True
        return obj.user == request.user
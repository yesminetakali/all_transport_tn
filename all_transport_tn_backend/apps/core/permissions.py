"""
Reusable DRF permission classes shared across apps (users, trajets,
reservations, transport, geolocalisation, notifications).
"""
from rest_framework import permissions
from apps.core.constants import UserRole


class IsOwner(permissions.BasePermission):
    """Object-level permission: only the owner (obj.user) can access."""

    owner_field = "user"

    def has_object_permission(self, request, view, obj):
        owner = getattr(obj, self.owner_field, None)
        return owner == request.user


class IsOwnerOrReadOnly(IsOwner):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return super().has_object_permission(request, view, obj)


class HasRole(permissions.BasePermission):
    """
    Generic role-check permission. Subclass or instantiate with
    `required_roles` set on the view, e.g.:

        class MyView(APIView):
            permission_classes = [HasRole]
            required_roles = [UserRole.ADMIN, UserRole.OPERATOR]
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        required_roles = getattr(view, "required_roles", None)
        if not required_roles:
            return True
        user_role = getattr(request.user, "role", None)
        return user_role in required_roles


class IsAdmin(HasRole):
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == UserRole.ADMIN
        )


class IsDriver(HasRole):
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == UserRole.DRIVER
        )


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return (
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == UserRole.ADMIN
        )


class IsSelfOrAdmin(permissions.BasePermission):
    """For user profile endpoints: users edit themselves, admins edit anyone."""

    def has_object_permission(self, request, view, obj):
        if getattr(request.user, "role", None) == UserRole.ADMIN:
            return True
        return obj == request.user or getattr(obj, "user", None) == request.user


class IsSelfOrAdminOrOperatorReadOnly(permissions.BasePermission):
    """
    Lecture (list/retrieve) : operator ou admin.
    Écriture : soi-même ou admin.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            role = getattr(request.user, "role", None)
            return role in (UserRole.OPERATOR, UserRole.ADMIN, UserRole.DRIVER)
        return True

    def has_object_permission(self, request, view, obj):
        if getattr(request.user, "role", None) == UserRole.ADMIN:
            return True
        if request.method in permissions.SAFE_METHODS:
            if getattr(request.user, "role", None) == UserRole.OPERATOR:
                return True
        return obj == request.user or getattr(obj, "user", None) == request.user
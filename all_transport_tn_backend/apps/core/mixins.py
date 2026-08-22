"""
Reusable mixins for views/viewsets and serializers.
"""
from apps.core.responses import APIResponse


class APIResponseMixin:
    """
    Mixin for DRF ViewSets/APIViews that wraps list/retrieve/create/update/
    destroy responses in the standard APIResponse envelope.
    """

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return APIResponse.success(data=serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return APIResponse.created(data=serializer.data)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return APIResponse.success(data=serializer.data, message="Mise à jour réussie")

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return APIResponse.no_content(message="Suppression réussie")


class SoftDeleteViewSetMixin:
    """Pairs with SoftDeleteModel: DELETE soft-deletes instead of removing the row."""

    def perform_destroy(self, instance):
        instance.delete()  # soft delete, since SoftDeleteModel overrides .delete()


class UserQuerysetMixin:
    """
    Restricts a queryset to objects owned by request.user, unless the
    user is an admin (in which case they see everything). Set
    `owner_field` on the view if it isn't "user".
    """
    owner_field = "user"

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if getattr(user, "role", None) == "admin":
            return qs
        return qs.filter(**{self.owner_field: user})


class MultiSerializerMixin:
    """
    Lets a ViewSet use different serializers per action, e.g.:
        serializer_action_map = {
            "list": TrajetListSerializer,
            "retrieve": TrajetDetailSerializer,
            "create": TrajetCreateSerializer,
        }
    """
    serializer_action_map = {}

    def get_serializer_class(self):
        return self.serializer_action_map.get(self.action, self.serializer_class)
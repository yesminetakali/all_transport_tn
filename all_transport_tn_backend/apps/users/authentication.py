"""
Custom authentication backend(s) for the users app.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q

UserModel = get_user_model()


class EmailAuthBackend(ModelBackend):
    """Authentifie via email (insensible à la casse)."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        email = kwargs.get("email") or username
        if email is None or password is None:
            return None

        query = Q(email__iexact=email)
        if hasattr(UserModel, "USERNAME_FIELD") and UserModel.USERNAME_FIELD != "email":
            query |= Q(**{f"{UserModel.USERNAME_FIELD}__iexact": email})

        try:
            user = UserModel._default_manager.get(query)
        except UserModel.DoesNotExist:
            UserModel().set_password(password)
            return None
        except UserModel.MultipleObjectsReturned:
            user = UserModel._default_manager.filter(query).order_by("id").first()

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def get_user(self, user_id):
        try:
            user = UserModel._default_manager.get(pk=user_id)
        except UserModel.DoesNotExist:
            return None
        return user if self.user_can_authenticate(user) else None
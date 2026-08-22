"""
Abstract base models shared by transport, trajets, reservations,
geolocalisation, notifications, and users apps.
"""
import uuid
from django.db import models


class TimeStampedModel(models.Model):
    """Adds created_at / updated_at to any model."""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Modifié le")

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    """Replaces the default integer PK with a UUID."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class SoftDeleteQuerySet(models.QuerySet):
    def alive(self):
        return self.filter(deleted_at__isnull=True)

    def dead(self):
        return self.filter(deleted_at__isnull=False)

    def delete(self):
        from django.utils import timezone
        return super().update(deleted_at=timezone.now())

    def hard_delete(self):
        return super().delete()


class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).alive()


class SoftDeleteModel(models.Model):
    """
    Soft delete support. `.delete()` sets deleted_at instead of removing
    the row. Use `all_objects` to include soft-deleted rows.
    """
    deleted_at = models.DateTimeField(null=True, blank=True, editable=False)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False, hard=False):
        if hard:
            return super().delete(using=using, keep_parents=keep_parents)
        from django.utils import timezone
        self.deleted_at = timezone.now()
        self.save(update_fields=["deleted_at"])

    def restore(self):
        self.deleted_at = None
        self.save(update_fields=["deleted_at"])

    @property
    def is_deleted(self):
        return self.deleted_at is not None


class BaseModel(UUIDModel, TimeStampedModel):
    """
    Standard base for most domain models across the project:
    UUID primary key + created_at/updated_at.
    Use BaseModelWithSoftDelete instead if the model needs soft deletion
    (e.g. Reservation, Trajet).
    """

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class BaseModelWithSoftDelete(UUIDModel, TimeStampedModel, SoftDeleteModel):
    class Meta:
        abstract = True
        ordering = ["-created_at"]

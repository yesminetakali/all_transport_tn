"""
Custom exceptions and centralized DRF exception handler.
Ensures every error returned by the API has a consistent shape:
{
    "success": false,
    "error": {
        "code": "SOME_ERROR_CODE",
        "message": "Human readable message",
        "details": {...}
    }
}
"""
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.response import Response


class BaseAPIException(APIException):
    """Base class for all custom, app-level exceptions."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "error"
    default_detail = "Une erreur est survenue."


class ResourceNotFound(BaseAPIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_code = "not_found"
    default_detail = "La ressource demandée est introuvable."


class ResourceConflict(BaseAPIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = "conflict"
    default_detail = "La ressource existe déjà ou est en conflit avec l'état actuel."


class InvalidStateTransition(BaseAPIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "invalid_state_transition"
    default_detail = "Transition d'état invalide."


class InsufficientPermissions(BaseAPIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_code = "forbidden"
    default_detail = "Vous n'avez pas la permission d'effectuer cette action."


class SeatsUnavailable(BaseAPIException):
    """Domain-specific: no seats left on a trajet."""
    status_code = status.HTTP_409_CONFLICT
    default_code = "seats_unavailable"
    default_detail = "Plus de places disponibles pour ce trajet."


class ReservationExpired(BaseAPIException):
    status_code = status.HTTP_410_GONE
    default_code = "reservation_expired"
    default_detail = "Cette réservation a expiré."


class ExternalServiceError(BaseAPIException):
    """For geolocation providers, SMS/push gateways, payment providers, etc."""
    status_code = status.HTTP_502_BAD_GATEWAY
    default_code = "external_service_error"
    default_detail = "Un service externe est indisponible."


def custom_exception_handler(exc, context):
    """
    Wraps DRF's default handler to produce a consistent error envelope.
    Register in settings:
        REST_FRAMEWORK = {
            "EXCEPTION_HANDLER": "apps.core.exceptions.custom_exception_handler"
        }
    """
    response = drf_exception_handler(exc, context)

    if response is None:
        # Unhandled exception -> generic 500, but don't leak internals
        return Response(
            {
                "success": False,
                "error": {
                    "code": "internal_error",
                    "message": "Une erreur interne est survenue.",
                    "details": None,
                },
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    code = getattr(exc, "default_code", "error")
    detail = response.data

    # Flatten DRF's default {"detail": "..."} or field-error dicts
    if isinstance(detail, dict) and "detail" in detail and len(detail) == 1:
        message = str(detail["detail"])
        details = None
    else:
        message = "Erreur de validation."
        details = detail

    response.data = {
        "success": False,
        "error": {
            "code": code,
            "message": message,
            "details": details,
        },
    }
    return response
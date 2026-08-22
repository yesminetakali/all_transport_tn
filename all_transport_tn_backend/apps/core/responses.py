"""
Standardized success response helpers, so every endpoint in the project
returns the same envelope shape as the error handler in exceptions.py.
"""
from rest_framework.response import Response
from rest_framework import status


class APIResponse:
    """Factory for consistent success responses."""

    @staticmethod
    def success(data=None, message="Succès", status_code=status.HTTP_200_OK, meta=None):
        payload = {
            "success": True,
            "message": message,
            "data": data,
        }
        if meta is not None:
            payload["meta"] = meta
        return Response(payload, status=status_code)
    
    @staticmethod
    def error(message="Une erreur est survenue", status_code=status.HTTP_400_BAD_REQUEST, details=None):
        payload = {
            "success": False,
            "message": message,
            "data": None,
        }
        if details is not None:
            payload["details"] = details
        return Response(payload, status=status_code)

    @staticmethod
    def created(data=None, message="Ressource créée avec succès"):
        return APIResponse.success(data=data, message=message, status_code=status.HTTP_201_CREATED)

    @staticmethod
    def no_content(message="Opération effectuée avec succès"):
        return Response(
            {"success": True, "message": message, "data": None},
            status=status.HTTP_204_NO_CONTENT,
        )

    @staticmethod
    def paginated(data, paginator, request, message="Succès"):
        """Use inside a view when bypassing DRF's default paginated response."""
        return APIResponse.success(
            data=data,
            message=message,
            meta={
                "count": paginator.page.paginator.count,
                "next": paginator.get_next_link(),
                "previous": paginator.get_previous_link(),
            },
        )
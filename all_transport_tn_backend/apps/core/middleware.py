"""
Custom middlewares for the core app.
"""
import logging
import time
import uuid

logger = logging.getLogger("apps")

# Champs à ne jamais logger même en DEBUG (mots de passe, tokens, etc.)
SENSITIVE_FIELDS = {
    "password", "password1", "password2", "password_confirm",
    "old_password", "new_password", "token", "access", "refresh",
    "authorization", "cin",  # CIN traité comme donnée sensible (identité)
}

# Endpoints trop bruyants / pas utiles à logger à chaque requête
EXCLUDED_PATHS_PREFIXES = (
    "/static/",
    "/media/",
    "/admin/jsi18n/",
    "/health/",
    "/favicon.ico",
)


class RequestLoggingMiddleware:
    """
    Logue chaque requête HTTP entrante avec : méthode, path, utilisateur,
    code de statut, durée en ms, et un request_id unique pour tracer une
    requête à travers plusieurs lignes de logs (utile en prod avec Celery
    et les tâches asynchrones déclenchées par la requête).

    Activer dans settings :
        MIDDLEWARE = [
            ...
            "apps.core.middleware.RequestLoggingMiddleware",
        ]
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith(EXCLUDED_PATHS_PREFIXES):
            return self.get_response(request)

        request_id = str(uuid.uuid4())[:8]
        request.request_id = request_id
        start_time = time.monotonic()

        response = self.get_response(request)

        duration_ms = round((time.monotonic() - start_time) * 1000, 2)
        user = getattr(request, "user", None)
        user_repr = (
            user.email if user and getattr(user, "is_authenticated", False) else "anonyme"
        )

        log_data = {
            "request_id": request_id,
            "method": request.method,
            "path": request.path,
            "status": response.status_code,
            "duration_ms": duration_ms,
            "user": user_repr,
            "ip": self._get_client_ip(request),
        }

        log_message = (
            f"[{request_id}] {request.method} {request.path} "
            f"-> {response.status_code} ({duration_ms}ms) user={user_repr}"
        )

        if response.status_code >= 500:
            logger.error(log_message, extra=log_data)
        elif response.status_code >= 400:
            logger.warning(log_message, extra=log_data)
        else:
            logger.info(log_message, extra=log_data)

        response["X-Request-ID"] = request_id
        return response

    @staticmethod
    def _get_client_ip(request):
        """Prend en compte un éventuel reverse proxy (nginx, load balancer)."""
        forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")


class SanitizeRequestBodyMixin:
    """
    Helper facultatif si tu veux plus tard logger aussi le corps de la
    requête (ex: pour du debug avancé) sans exposer de données sensibles.
    Pas branché par défaut dans RequestLoggingMiddleware pour rester léger.
    """

    @staticmethod
    def sanitize(data: dict) -> dict:
        if not isinstance(data, dict):
            return data
        return {
            key: ("***" if key.lower() in SENSITIVE_FIELDS else value)
            for key, value in data.items()
        }
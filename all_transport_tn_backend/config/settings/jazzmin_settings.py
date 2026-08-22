"""
Configuration Jazzmin pour l'admin Django de all_transport_tn.
Réorganise le menu par domaine métier, avec icônes Font Awesome,
pour un admin plus lisible malgré le nombre d'apps.
"""

JAZZMIN_SETTINGS = {
    # ── Identité ────────────────────────────────────────────────────────
    "site_title": "all_transport_tn Admin",
    "site_header": "all_transport_tn",
    "site_brand": "all_transport_tn",
    "site_logo": None,
    "login_logo": None,
    "site_logo_classes": "img-circle",
    "site_icon": None,
    "welcome_sign": "Bienvenue sur l'administration all_transport_tn",
    "copyright": "all_transport_tn © 2026",
    "search_model": ["users.CustomUser", "trajets.Trajet", "reservations.Reservation"],

    # ── Barre du haut ───────────────────────────────────────────────────
    "topmenu_links": [
        {"name": "Accueil", "url": "admin:index", "permissions": ["auth.view_user"]},
        {"name": "Documentation API", "url": "/api/schema/swagger-ui/", "new_window": True},
        {"model": "users.CustomUser"},
    ],

    # ── Barre latérale (menu principal) ─────────────────────────────────
    "show_sidebar": True,
    "navigation_expanded": False,  # menus repliés par défaut = plus ordonné
    "hide_apps": [],
    "hide_models": [],

    # Ordre des apps dans le menu, par domaine métier
    "order_with_respect_to": [
        "users",
        "transport",
        "inventaire",
        "trajets",
        "reservations",
        "geolocalisation",
        "notifications",
        "auth",
        "token_blacklist",
        "django_celery_beat",
        "django_celery_results",
    ],

    # ── Icônes par app et par modèle (Font Awesome) ─────────────────────
    "icons": {
        # Auth Django
        "auth": "fas fa-users-cog",
        "auth.Group": "fas fa-users",

        # Users
        "users": "fas fa-id-card",
        "users.CustomUser": "fas fa-user",
        "users.DriverProfile": "fas fa-id-badge",
        "users.OperatorProfile": "fas fa-building",
        "users.Subscription": "fas fa-star",

        # Transport
        "transport": "fas fa-bus",
        "transport.MoyenTransport": "fas fa-bus-alt",

        # Inventaire
        "inventaire": "fas fa-tools",
        "inventaire.Maintenance": "fas fa-wrench",
        "inventaire.DocumentVehicule": "fas fa-file-alt",

        # Trajets
        "trajets": "fas fa-route",
        "trajets.Trajet": "fas fa-map-signs",

        # Reservations
        "reservations": "fas fa-ticket-alt",
        "reservations.Reservation": "fas fa-clipboard-check",
        "reservations.Paiement": "fas fa-money-bill-wave",

        # Geolocalisation
        "geolocalisation": "fas fa-map-marker-alt",
        "geolocalisation.PositionGPS": "fas fa-satellite-dish",

        # Notifications
        "notifications": "fas fa-bell",
        "notifications.Notification": "fas fa-envelope",
        "notifications.AlertRule": "fas fa-exclamation-triangle",

        # Système / technique (discret)
        "token_blacklist": "fas fa-key",
        "django_celery_beat": "fas fa-clock",
        "django_celery_results": "fas fa-tasks",
        "authtoken": "fas fa-key",
    },
    "default_icon_parents": "fas fa-folder",
    "default_icon_children": "fas fa-circle",

    # ── Formulaires : onglets pour les modèles avec relations ───────────
    "related_modal_active": True,

    # ── UI générale ──────────────────────────────────────────────────────
    "changeform_format": "horizontal_tabs",
    "changeform_format_overrides": {
        "users.CustomUser": "collapsible",
        "reservations.Reservation": "horizontal_tabs",
    },

    "custom_links": {
        "trajets": [{
            "name": "Voir Swagger",
            "url": "/api/schema/swagger-ui/",
            "icon": "fas fa-book",
            "new_window": True,
        }],
    },

    "use_google_fonts_cdn": True,
    "show_ui_builder": False,  # désactive l'éditeur UI en live (pas nécessaire en prod)
}

JAZZMIN_UI_TWEAKS = {
    "navbar_small_text": False,
    "footer_small_text": False,
    "body_small_text": False,
    "brand_small_text": False,
    "brand_colour": "navbar-success",
    "accent": "accent-success",
    "navbar": "navbar-white navbar-light",
    "no_navbar_border": False,
    "navbar_fixed": True,
    "layout_boxed": False,
    "footer_fixed": False,
    "sidebar_fixed": True,
    "sidebar": "sidebar-dark-success",
    "sidebar_nav_small_text": False,
    "sidebar_disable_expand": False,
    "sidebar_nav_child_indent": True,
    "sidebar_nav_compact_style": False,
    "sidebar_nav_legacy_style": False,
    "sidebar_nav_flat_style": False,
    "theme": "flatly",
    "dark_mode_theme": None,
    "button_classes": {
        "primary": "btn-success",
        "secondary": "btn-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    },
}

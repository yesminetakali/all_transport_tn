"""
Standardized pagination classes so paginated list responses match the same
envelope shape as APIResponse in responses.py:

{
    "success": true,
    "message": "Succès",
    "data": [...],
    "meta": {
        "count": 132,
        "page": 2,
        "page_size": 20,
        "total_pages": 7,
        "next": "http://.../?page=3",
        "previous": "http://.../?page=1"
    }
}
"""
from collections import OrderedDict

from rest_framework.pagination import (
    PageNumberPagination,
    LimitOffsetPagination,
    CursorPagination,
)
from rest_framework.response import Response

from apps.core.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE


class StandardResultsPagination(PageNumberPagination):
    """
    Default pagination for most list endpoints (transport, trajets,
    reservations, users, notifications).

    Query params:
        ?page=2&page_size=50
    """
    page_size = DEFAULT_PAGE_SIZE
    page_size_query_param = "page_size"
    max_page_size = MAX_PAGE_SIZE

    def get_paginated_response(self, data):
        return Response(
            OrderedDict(
                [
                    ("success", True),
                    ("message", "Succès"),
                    ("data", data),
                    (
                        "meta",
                        OrderedDict(
                            [
                                ("count", self.page.paginator.count),
                                ("page", self.page.number),
                                ("page_size", self.get_page_size(self.request)),
                                ("total_pages", self.page.paginator.num_pages),
                                ("next", self.get_next_link()),
                                ("previous", self.get_previous_link()),
                            ]
                        ),
                    ),
                ]
            )
        )

    def get_paginated_response_schema(self, schema):
        """Keeps drf-spectacular / drf-yasg schema generation accurate."""
        return {
            "type": "object",
            "properties": {
                "success": {"type": "boolean", "example": True},
                "message": {"type": "string", "example": "Succès"},
                "data": schema,
                "meta": {
                    "type": "object",
                    "properties": {
                        "count": {"type": "integer", "example": 132},
                        "page": {"type": "integer", "example": 2},
                        "page_size": {"type": "integer", "example": 20},
                        "total_pages": {"type": "integer", "example": 7},
                        "next": {"type": "string", "nullable": True},
                        "previous": {"type": "string", "nullable": True},
                    },
                },
            },
        }


class LargeResultsPagination(StandardResultsPagination):
    """For admin/back-office list views that need bigger pages by default."""
    page_size = 50
    max_page_size = 200


class SmallResultsPagination(StandardResultsPagination):
    """For mobile app endpoints (passenger-facing) where payload size matters."""
    page_size = 10
    max_page_size = 30


class LimitOffsetResultsPagination(LimitOffsetPagination):
    """
    Alternative to page-number pagination, useful for infinite-scroll UIs
    (e.g. notifications feed).

    Query params:
        ?limit=20&offset=40
    """
    default_limit = DEFAULT_PAGE_SIZE
    max_limit = MAX_PAGE_SIZE

    def get_paginated_response(self, data):
        return Response(
            OrderedDict(
                [
                    ("success", True),
                    ("message", "Succès"),
                    ("data", data),
                    (
                        "meta",
                        OrderedDict(
                            [
                                ("count", self.count),
                                ("limit", self.limit),
                                ("offset", self.offset),
                                ("next", self.get_next_link()),
                                ("previous", self.get_previous_link()),
                            ]
                        ),
                    ),
                ]
            )
        )


class TimestampCursorPagination(CursorPagination):
    """
    Cursor-based pagination for high-churn, real-time-ish feeds where rows
    are constantly inserted (e.g. geolocalisation position pings,
    live notifications). Avoids the "page drift" problem of PageNumberPagination
    when new rows are inserted between requests.

    Requires the model to have a `created_at` (or similar) indexed field.
    """
    page_size = DEFAULT_PAGE_SIZE
    max_page_size = MAX_PAGE_SIZE
    ordering = "-created_at"
    cursor_query_param = "cursor"

    def get_paginated_response(self, data):
        return Response(
            OrderedDict(
                [
                    ("success", True),
                    ("message", "Succès"),
                    ("data", data),
                    (
                        "meta",
                        OrderedDict(
                            [
                                ("next", self.get_next_link()),
                                ("previous", self.get_previous_link()),
                            ]
                        ),
                    ),
                ]
            )
        )
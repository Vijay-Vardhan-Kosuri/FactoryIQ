"""Standard pagination classes."""

from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """Paginates list responses with configurable page_size."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 200

# [PR-113] Configure bounded standard page-size pagination

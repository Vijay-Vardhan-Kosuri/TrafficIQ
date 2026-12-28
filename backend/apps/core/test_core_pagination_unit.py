"""Unit tests for StandardResultsSetPagination."""
from apps.core.pagination import StandardResultsSetPagination


def test_pagination_defaults():
    p = StandardResultsSetPagination()
    assert p.page_size == 25
    assert p.max_page_size == 200
    assert p.page_size_query_param == "page_size"

import pytest

from src.mcp_servers.web_search.server import _validate_search_request


def test_search_request_trims_query_and_accepts_default_limit():
    assert _validate_search_request("  python mcp  ", 5) == ("python mcp", 5)


@pytest.mark.parametrize("query", ["", "   ", None, 123])
def test_search_request_rejects_empty_or_non_string_query(query):
    with pytest.raises(ValueError):
        _validate_search_request(query, 5)


@pytest.mark.parametrize("limit", [0, -1, 11, 1.5, True, "5", None])
def test_search_request_rejects_invalid_result_limit(limit):
    with pytest.raises(ValueError):
        _validate_search_request("python", limit)


@pytest.mark.parametrize("limit", [1, 5, 10])
def test_search_request_accepts_limits_within_bounds(limit):
    assert _validate_search_request("python", limit) == ("python", limit)

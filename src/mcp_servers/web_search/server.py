from ddgs import DDGS
from mcp.server import MCPServer

mcp = MCPServer("web-search-mcp")
MAX_RESULTS = 10
SEARCH_TIMEOUT_SECONDS = 15


def _validate_search_request(query: str, max_results: int) -> tuple[str, int]:
    """Normalize and validate user-controlled search parameters."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")
    if not isinstance(max_results, int) or isinstance(max_results, bool):
        raise ValueError("max_results must be an integer")
    if not 1 <= max_results <= MAX_RESULTS:
        raise ValueError(f"max_results must be between 1 and {MAX_RESULTS}")
    return query.strip(), max_results


@mcp.tool()
def search_web(query: str, max_results: int = 5) -> list[dict]:
    """Search the web. max_results must be between 1 and 10."""
    try:
        query, max_results = _validate_search_request(query, max_results)
        with DDGS(timeout=SEARCH_TIMEOUT_SECONDS) as ddgs:
            return [
                {
                    "title": item.get("title", ""),
                    "url": item.get("href", ""),
                    "snippet": item.get("body", ""),
                }
                for item in ddgs.text(query, max_results=max_results)
            ]
    except ValueError as exc:
        return [{"error": str(exc)}]
    except Exception:
        # Avoid returning provider internals, credentials, or stack details to the caller.
        return [{"error": "Web search is temporarily unavailable. Please try again later."}]


@mcp.tool()
def search_news(query: str, max_results: int = 5) -> list[dict]:
    """Search recent news. max_results must be between 1 and 10."""
    try:
        query, max_results = _validate_search_request(query, max_results)
        with DDGS(timeout=SEARCH_TIMEOUT_SECONDS) as ddgs:
            return [
                {
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "date": item.get("date", ""),
                    "source": item.get("source", ""),
                    "snippet": item.get("body", ""),
                }
                for item in ddgs.news(query, max_results=max_results)
            ]
    except ValueError as exc:
        return [{"error": str(exc)}]
    except Exception:
        return [{"error": "News search is temporarily unavailable. Please try again later."}]


if __name__ == "__main__":
    mcp.run()

from finscope.capabilities.web_search.schemas import SearchResult


def merge_sources(
        current: dict[str, SearchResult],
        incoming: dict[str, SearchResult],
) -> dict[str, SearchResult]:
    return incoming | current

from finscope.capabilities.web_search.schemas import SearchResult


def format_sources(
        sources: dict[str, SearchResult],
) -> str:
    return "\n\n".join(
        f"Title: {source.title}\n"
        f"URL: {url}\n"
        f"Snippet: {source.snippet}\n"
        f"Published at: {source.published_at or 'Unknown'}"
        for url, source in sources.items()
    )

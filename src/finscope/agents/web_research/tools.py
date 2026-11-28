from langchain_core.messages import ToolMessage
from langchain_core.tools import tool, BaseTool
from langgraph.prebuilt import ToolRuntime
from langgraph.types import Command

from finscope.agents.web_research.context import WebResearchContext
from finscope.agents.web_research.state import WebResearchState
from finscope.capabilities.web_scraping.schemas import ScrapeRequest, ScrapeResult
from finscope.capabilities.web_scraping.service import WebScrapingService
from finscope.capabilities.web_search.schemas import SearchRequest
from finscope.capabilities.web_search.service import WebSearchService


def build_web_search_tool(
        web_search_service: WebSearchService,
) -> BaseTool:
    @tool
    async def web_search(
            search_request: SearchRequest,
            runtime: ToolRuntime[WebResearchContext, WebResearchState],
    ) -> Command:
        """Discover relevant web pages and primary sources for research.

        Returns titles, URLs, short snippets, and publication dates
        when available.

        Search results are preliminary evidence, not verified facts.
        Use this tool to discover sources, not to retrieve their
        full content.

        Once a relevant source is found, use web_scrape to examine
        its contents instead of repeatedly searching for the same
        information.
        """
        results = await web_search_service.search(search_request)

        return Command(
            update={
                "sources": {
                    str(result.url): result
                    for result in results
                },
                "messages": [
                    ToolMessage(
                        content=f"Discovered {len(results)} search results.",
                        tool_call_id=runtime.tool_call_id,
                    )
                ],
            }
        )

    return web_search


def build_web_scraping_tool(web_scraping_service: WebScrapingService) -> BaseTool:
    @tool
    async def web_scrape(
            request: ScrapeRequest,
    ) -> ScrapeResult:
        """Retrieve detailed content from a specific web page.

        Use this tool to read and verify information from sources
        discovered through web_search.

        You should use this tool when:
        - A relevant primary source has been discovered.
        - Financial figures or statistics require verification.
        - Search snippets contain incomplete or conflicting information.
        - Detailed evidence is needed to support research findings.

        Prefer scraping a relevant source over performing another
        search for information likely contained on that page.

        If scraping fails, select an alternative source.
        Do not repeatedly scrape blocked or inaccessible pages.
        """
        return await web_scraping_service.scrape(request)

    return web_scrape


def build_web_research_tools(
        web_search_service: WebSearchService,
        web_scraping_service: WebScrapingService,
) -> list[BaseTool]:
    return [
        build_web_search_tool(web_search_service),
        build_web_scraping_tool(web_scraping_service),
    ]

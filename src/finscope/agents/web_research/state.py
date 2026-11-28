from typing import Annotated

from langchain.agents import AgentState

from finscope.agents.web_research.reducers import merge_sources
from finscope.capabilities.web_search.schemas import SearchResult


class WebResearchState(AgentState):
    sources: Annotated[
        dict[str, SearchResult],
        merge_sources,
    ]

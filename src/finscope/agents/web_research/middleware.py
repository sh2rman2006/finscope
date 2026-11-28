from typing import Callable, Awaitable

from langchain.agents.middleware import wrap_tool_call, wrap_model_call, ModelRequest, ModelResponse
from langchain_core.messages import ToolMessage, AIMessage
from langchain_core.tools import BaseTool
from langgraph.prebuilt.tool_node import ToolCallRequest
from langgraph.types import Command

from finscope.capabilities.web_scraping.exceptions import WebScrapingFailedError
from finscope.capabilities.web_search.exceptions import WebSearchError


@wrap_tool_call
async def handle_tool_errors(request, handler):
    try:
        return await handler(request)
    except (WebScrapingFailedError, WebSearchError) as e:
        return ToolMessage(
            content=str(e),
            tool_call_id=request.tool_call["id"],
            status="error",
        )


TOOL_LIMITS = {
    "web_search": 5,
    "web_scrape": 3,
}


@wrap_model_call
async def filter_available_tools(
        request: ModelRequest,
        handler: Callable[
            [ModelRequest],
            Awaitable[ModelResponse],
        ],
) -> ModelResponse:
    counts = request.state.get("run_tool_call_count", {})

    available_tools = [
        tool
        for tool in request.tools
        if not isinstance(tool, BaseTool)
           or tool.name not in TOOL_LIMITS
           or counts.get(tool.name, 0) < TOOL_LIMITS[tool.name]
    ]

    return await handler(
        request.override(tools=available_tools)
    )


@wrap_tool_call
async def deduplicate_tool_calls(
        request: ToolCallRequest,
        handler: Callable[
            [ToolCallRequest],
            Awaitable[ToolMessage | Command],
        ],
) -> ToolMessage | Command:
    current_call = request.tool_call

    for message in request.state["messages"]:
        if isinstance(message, AIMessage):
            for tool_call in message.tool_calls:
                if (
                        tool_call["id"] != current_call["id"]
                        and tool_call["name"] == current_call["name"]
                        and tool_call["args"] == current_call["args"]
                ):
                    return ToolMessage(
                        content="Duplicate tool call. Use the previous result.",
                        tool_call_id=current_call["id"]
                    )

    return await handler(request)

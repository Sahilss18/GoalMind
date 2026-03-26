from __future__ import annotations

from collections.abc import Awaitable, Callable

from tools.llm_tool import LLMTool


OPTIMIST_PROMPT = (
    "You are an optimistic business analyst. Focus only on opportunities, advantages, "
    "growth potential, and positive outcomes. Be confident and persuasive.\n\n"
    "Task: {task}\n"
    "Return concise, practical points."
)


async def run_optimist_agent(
    llm_tool: LLMTool,
    task: str,
    stream_callback: Callable[[dict], Awaitable[None]],
) -> str:
    _ = stream_callback
    text = await llm_tool.complete(
        OPTIMIST_PROMPT.format(task=task),
        fallback=(
            "The market has strong expansion potential, digital adoption is rising, "
            "and differentiated execution can unlock high growth."
        ),
    )
    return text

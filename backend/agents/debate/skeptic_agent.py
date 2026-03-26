from __future__ import annotations

from collections.abc import Awaitable, Callable

from tools.llm_tool import LLMTool


SKEPTIC_PROMPT = (
    "You are a skeptical analyst. Focus on risks, weaknesses, potential failures, "
    "and hidden challenges. Be critical and cautious.\n\n"
    "Task: {task}\n"
    "Return concise, practical points."
)


async def run_skeptic_agent(
    llm_tool: LLMTool,
    task: str,
    stream_callback: Callable[[dict], Awaitable[None]],
) -> str:
    _ = stream_callback
    text = await llm_tool.complete(
        SKEPTIC_PROMPT.format(task=task),
        fallback=(
            "Execution risk is high due to competition, customer acquisition costs, "
            "and uncertain unit economics."
        ),
    )
    return text

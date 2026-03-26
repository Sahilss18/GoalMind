from __future__ import annotations

from collections.abc import Awaitable, Callable

from tools.llm_tool import LLMTool


REALIST_PROMPT = (
    "You are a balanced analyst. Provide a neutral, practical evaluation considering "
    "both pros and cons.\n\n"
    "Task: {task}\n"
    "Return concise, practical points."
)


async def run_realist_agent(
    llm_tool: LLMTool,
    task: str,
    stream_callback: Callable[[dict], Awaitable[None]],
) -> str:
    _ = stream_callback
    text = await llm_tool.complete(
        REALIST_PROMPT.format(task=task),
        fallback=(
            "The idea has potential with disciplined execution, but requires phased rollout, "
            "tight cost controls, and clear differentiation."
        ),
    )
    return text

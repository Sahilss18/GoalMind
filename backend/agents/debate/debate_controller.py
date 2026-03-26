from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any

from agents.debate.optimist_agent import run_optimist_agent
from agents.debate.realist_agent import run_realist_agent
from agents.debate.skeptic_agent import run_skeptic_agent
from agents.debate.synthesizer_agent import run_synthesizer_agent
from tools.llm_tool import LLMTool


def _chunk_text(text: str, chunk_size: int = 28) -> list[str]:
    return [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)] if text else [""]


async def _stream_chunks(
    agent: str,
    text: str,
    stream_callback: Callable[[dict[str, Any]], Awaitable[None]],
) -> None:
    for chunk in _chunk_text(text):
        await stream_callback({"agent": agent, "type": "partial", "content": chunk})
        await asyncio.sleep(0.03)


async def _run_with_retry(
    agent_name: str,
    runner: Callable[[LLMTool, str, Callable[[dict[str, Any]], Awaitable[None]]], Awaitable[str]],
    llm_tool: LLMTool,
    task: str,
    stream_callback: Callable[[dict[str, Any]], Awaitable[None]],
    timeout_seconds: int = 45,
) -> str:
    error: Exception | None = None
    for attempt in range(2):
        try:
            result = await asyncio.wait_for(runner(llm_tool, task, stream_callback), timeout=timeout_seconds)
            await _stream_chunks(agent_name, result, stream_callback)
            await stream_callback({"agent": agent_name, "type": "final", "content": result})
            return result
        except Exception as exc:
            error = exc
            await stream_callback(
                {
                    "agent": agent_name,
                    "type": "status",
                    "content": f"Retrying after failure (attempt {attempt + 1}).",
                }
            )
    await stream_callback(
        {
            "agent": agent_name,
            "type": "final",
            "content": f"Agent failed: {error}",
        }
    )
    return f"Agent failed: {error}"


async def run_debate(
    task: str,
    llm_tool: LLMTool,
    stream_callback: Callable[[dict[str, Any]], Awaitable[None]],
) -> dict[str, Any]:
    await stream_callback({"agent": "system", "type": "status", "content": "Debate started"})

    optimist_coro = _run_with_retry("optimist", run_optimist_agent, llm_tool, task, stream_callback)
    skeptic_coro = _run_with_retry("skeptic", run_skeptic_agent, llm_tool, task, stream_callback)
    realist_coro = _run_with_retry("realist", run_realist_agent, llm_tool, task, stream_callback)

    optimist_text, skeptic_text, realist_text = await asyncio.gather(
        optimist_coro,
        skeptic_coro,
        realist_coro,
    )

    synthesis = await run_synthesizer_agent(
        llm_tool=llm_tool,
        task=task,
        optimist=optimist_text,
        skeptic=skeptic_text,
        realist=realist_text,
    )

    synthesis_text = (
        f"Agreements: {synthesis.get('agreements', '')}\n"
        f"Conflicts: {synthesis.get('conflicts', '')}\n"
        f"Decision: {synthesis.get('final_recommendation', '')}\n"
        f"Confidence: {synthesis.get('confidence_score', 0)}"
    )
    await _stream_chunks("synthesizer", synthesis_text, stream_callback)
    await stream_callback({"agent": "synthesizer", "type": "final", "content": synthesis})

    await stream_callback({"agent": "system", "type": "status", "content": "Debate completed"})

    return {
        "optimist": optimist_text,
        "skeptic": skeptic_text,
        "realist": realist_text,
        "synthesis": synthesis,
    }

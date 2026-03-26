from __future__ import annotations

from typing import Any

from tools.llm_tool import LLMTool
from utils.json_utils import extract_json


SYNTHESIZER_PROMPT = """
You are a decision expert. Combine all perspectives. Identify agreements, conflicts,
and provide a final balanced recommendation with reasoning and a confidence score.

Task:
{task}

Optimist:
{optimist}

Skeptic:
{skeptic}

Realist:
{realist}

Return strict JSON:
{{
  "agreements": "...",
  "conflicts": "...",
  "final_recommendation": "...",
  "confidence_score": 0.0
}}
""".strip()


async def run_synthesizer_agent(
    llm_tool: LLMTool,
    task: str,
    optimist: str,
    skeptic: str,
    realist: str,
) -> dict[str, Any]:
    text = await llm_tool.complete(
        SYNTHESIZER_PROMPT.format(
            task=task,
            optimist=optimist,
            skeptic=skeptic,
            realist=realist,
        ),
        fallback=(
            '{"agreements":"Market has opportunity if execution is strong.",' \
            '"conflicts":"Growth optimism vs cost and competition risks.",' \
            '"final_recommendation":"Launch a staged pilot, validate unit economics, then scale.",' \
            '"confidence_score":0.78}'
        ),
    )

    fallback = {
        "agreements": "Opportunity exists with careful execution.",
        "conflicts": "Upside is meaningful but risk is non-trivial.",
        "final_recommendation": "Run a pilot first and scale after metrics validation.",
        "confidence_score": 0.78,
    }
    parsed = extract_json(text, fallback=fallback)
    if not isinstance(parsed, dict):
        return fallback
    return parsed

from __future__ import annotations

from typing import Any

from tools.llm_tool import LLMTool


COMPARE_PROMPT = """
Compare these two analyses.

OLD:
{old_output}

NEW:
{new_output}

Identify ONLY meaningful changes in:
- Market trends
- Risks
- Opportunities
- Final recommendation

Ignore minor wording differences.

Return JSON:
{{
  "significant_change": true,
  "changes": ["..."],
  "impact_level": "low|medium|high"
}}
""".strip()


def _extract_recommendation(payload: dict[str, Any]) -> str:
    sections = payload.get("sections", {}) if isinstance(payload, dict) else {}
    if isinstance(sections, dict):
        recommendation = sections.get("Recommendation") or sections.get("Synthesis")
        if isinstance(recommendation, str):
            return recommendation
    return ""


async def compare_outputs(
    llm_tool: LLMTool,
    old_output: dict[str, Any],
    new_output: dict[str, Any],
) -> dict[str, Any]:
    old_reco = _extract_recommendation(old_output)
    new_reco = _extract_recommendation(new_output)

    fallback = {
        "significant_change": old_reco.strip() != new_reco.strip(),
        "changes": ["Recommendation changed"] if old_reco.strip() != new_reco.strip() else [],
        "impact_level": "medium" if old_reco.strip() != new_reco.strip() else "low",
    }

    result = await llm_tool.complete_json(
        COMPARE_PROMPT.format(old_output=old_output, new_output=new_output),
        fallback=fallback,
    )

    if not isinstance(result, dict):
        return fallback

    significant = bool(result.get("significant_change", False))
    changes = result.get("changes", [])
    if not isinstance(changes, list):
        changes = [str(changes)]
    impact = str(result.get("impact_level", "low")).lower()
    if impact not in {"low", "medium", "high"}:
        impact = "low"

    return {
        "significant_change": significant,
        "changes": [str(item) for item in changes],
        "impact_level": impact,
    }

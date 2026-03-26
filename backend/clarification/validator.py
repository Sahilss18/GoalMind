from __future__ import annotations

import re

from tools.llm_tool import LLMTool


_llm = LLMTool()


def _has_action_keyword(text: str) -> bool:
    action_keywords = {
        "analyze",
        "build",
        "create",
        "design",
        "evaluate",
        "generate",
        "plan",
        "prepare",
        "research",
        "scale",
        "validate",
    }
    return any(keyword in text for keyword in action_keywords)


def _is_obviously_incomplete(text: str, word_count: int) -> bool:
    vague_phrases = {
        "help me",
        "i need help",
        "analyze my idea",
        "evaluate this",
        "plan something",
        "startup help",
        "i have a startup idea",
    }

    if any(phrase in text for phrase in vague_phrases):
        return True

    if " and " in text and word_count <= 7:
        return True

    vague_tokens = {"idea", "something", "this", "help"}
    token_hits = sum(1 for token in vague_tokens if token in text)
    if token_hits >= 2:
        return True

    if word_count < 6:
        return True

    return False


def _has_specific_context(text: str) -> bool:
    specificity_markers = {
        "for ",
        "targeting",
        "in ",
        "within",
        "by ",
        "30-day",
        "7-day",
        "market",
        "strategy",
    }
    return any(marker in text for marker in specificity_markers)


async def is_input_complete(user_input: str) -> bool:
    normalized = user_input.strip()
    word_count = len(re.findall(r"[A-Za-z0-9']+", normalized))

    lowered = normalized.lower()
    if _is_obviously_incomplete(lowered, word_count):
        return False

    if _has_action_keyword(lowered) and (word_count >= 9 or _has_specific_context(lowered)):
        return True

    prompt = (
        "Is the following input clear, specific, and actionable for an AI system to proceed? "
        "Answer only YES or NO.\n\n"
        f"Input: {normalized}"
    )

    # Keep behavior deterministic when provider is unavailable.
    verdict = (await _llm.complete(prompt, fallback="NO")).strip().upper()
    if verdict.startswith("YES"):
        return True
    if verdict.startswith("NO"):
        return False

    # Safety fallback for noisy model output.
    return False

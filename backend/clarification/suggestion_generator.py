from __future__ import annotations

import re
from typing import Any
from typing import TypedDict

from tools.llm_tool import LLMTool


_llm = LLMTool()

_DEFAULT_OPTIONS = [
    "Analyze startup idea",
    "Plan product launch",
    "Evaluate business model",
]


class ClarificationTemplate(TypedDict):
    question: str
    options: list[str]


def _topic_from_input(user_input: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9']+", user_input.lower())
    if not tokens:
        return "your goal"

    stop_words = {
        "a",
        "an",
        "the",
        "me",
        "my",
        "with",
        "for",
        "to",
        "help",
        "please",
        "can",
        "you",
    }
    filtered = [token for token in tokens if token not in stop_words]
    base = filtered if filtered else tokens
    return " ".join(base[:5])


def _template_for_input(user_input: str) -> ClarificationTemplate | None:
    text = user_input.strip().lower()

    if "analyze and plan" in text and "startup" in text:
        return {
            "question": "Do you want analysis, planning, or both for your startup?",
            "options": ["Analyze startup idea", "Plan product launch", "Do both"],
        }

    if "startup help" in text and "scal" in text:
        return {
            "question": "What kind of scaling help do you need?",
            "options": ["Analyze scalability", "Growth strategy", "Expansion planning"],
        }

    if "i have a startup idea" in text:
        return {
            "question": "What do you want to do first with your startup idea?",
            "options": ["Analyze startup idea", "Validate business model", "Find competitors"],
        }

    if "help me with my startup" in text:
        return {
            "question": "Which startup support do you need right now?",
            "options": ["Analyze startup idea", "Plan product launch", "Evaluate business model"],
        }

    if "analyze my idea" in text:
        return {
            "question": "What type of idea do you want to analyze?",
            "options": ["Startup idea", "Business proposal", "Product idea"],
        }

    if text in {"i need help", "need help"}:
        return {
            "question": "What kind of help are you looking for?",
            "options": ["Business analysis", "Product planning", "Market research"],
        }

    if "evaluate this" in text:
        return {
            "question": "What do you want to evaluate?",
            "options": ["Evaluate startup idea", "Evaluate business model", "Evaluate product concept"],
        }

    if "plan something" in text and "app" in text:
        return {
            "question": "What should be planned for your app?",
            "options": ["Product launch plan", "Marketing strategy", "Feature roadmap"],
        }

    return None


def _contextual_fallback(user_input: str) -> list[str]:
    topic = _topic_from_input(user_input)
    return [
        f"Analyze {topic}",
        f"Create a step-by-step plan for {topic}",
        f"Define success metrics for {topic}",
    ]


async def generate_clarification_question(user_input: str) -> str:
    template = _template_for_input(user_input)
    if template:
        return template["question"]

    prompt = (
        f"User input: {user_input.strip()}\n\n"
        "Ask one short clarifying question that helps make this input specific and actionable. "
        "Return only the question text."
    )
    fallback = "What specific outcome do you want, and in what timeframe?"
    question = (await _llm.complete(prompt, fallback=fallback)).strip()
    if not question:
        return fallback
    return question


async def generate_suggestions(user_input: str) -> list[str]:
    template = _template_for_input(user_input)
    if template:
        return template["options"]

    prompt = (
        f"User input: {user_input.strip()}\n\n"
        "The input is unclear. Suggest 3-5 possible user intents as short actionable options.\n\n"
        "Return JSON:\n"
        "{\n"
        '  "options": [\n'
        '    "Analyze startup idea",\n'
        '    "Plan product launch",\n'
        '    "Evaluate business model"\n'
        "  ]\n"
        "}"
    )

    contextual_defaults = _contextual_fallback(user_input)
    parsed: Any = await _llm.complete_json(prompt, fallback={"options": contextual_defaults})
    options = parsed.get("options") if isinstance(parsed, dict) else None

    if not isinstance(options, list):
        return contextual_defaults

    cleaned: list[str] = []
    for option in options:
        if isinstance(option, str):
            value = option.strip()
            if value and value not in cleaned:
                cleaned.append(value)
        if len(cleaned) >= 5:
            break

    if len(cleaned) < 3:
        for fallback in contextual_defaults:
            if fallback not in cleaned:
                cleaned.append(fallback)
            if len(cleaned) >= 3:
                break

    return cleaned

from __future__ import annotations

from typing import Any

from clarification.suggestion_generator import generate_clarification_question
from clarification.suggestion_generator import generate_suggestions
from clarification.validator import is_input_complete


async def handle_input(user_input: str) -> dict[str, Any]:
    cleaned_input = user_input.strip()

    if not cleaned_input:
        return {
            "status": "needs_clarification",
            "question": "What do you want the AI to accomplish, and by when?",
            "options": [
                "Describe your startup challenge",
                "Plan a go-to-market strategy",
                "Validate your product idea",
            ],
        }

    if not await is_input_complete(cleaned_input):
        suggestions = await generate_suggestions(cleaned_input)
        question = await generate_clarification_question(cleaned_input)
        return {
            "status": "needs_clarification",
            "question": question,
            "options": suggestions,
        }

    return {
        "status": "proceed",
        "goal": cleaned_input,
    }

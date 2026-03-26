from __future__ import annotations

from typing import Any


def send_alert(user_id: str, goal: str, changes: list[str], impact_level: str) -> dict[str, Any]:
    message = {
        "title": "Significant Update Detected",
        "user": user_id,
        "goal": goal,
        "impact_level": impact_level,
        "changes": changes,
        "recommended_action": "Re-evaluate strategy with latest market signals.",
    }
    return message

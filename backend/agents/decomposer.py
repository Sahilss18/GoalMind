from __future__ import annotations

import os
from typing import Any

from memory.state import TaskItem
from tools.llm_tool import LLMTool
from utils.prompts import TASK_DECOMPOSITION_PROMPT


MINIMAL_TASKS = [
    {"id": 1, "task": "Define problem, customer persona, and unique value proposition", "depends_on": [], "agent": "strategy"},
    {"id": 2, "task": "Research market opportunity and competitor landscape", "depends_on": [1], "agent": "research"},
    {"id": 3, "task": "Design product blueprint and business model with unit economics", "depends_on": [1, 2], "agent": "product"},
    {"id": 4, "task": "Create go-to-market strategy and investor pitch narrative", "depends_on": [2, 3], "agent": "growth"},
]

DEFAULT_TASKS = [
    {"id": 1, "task": "Define problem statement, customer persona, and value proposition", "depends_on": [], "agent": "strategy"},
    {"id": 2, "task": "Market sizing and demand analysis (TAM/SAM/SOM)", "depends_on": [1], "agent": "research"},
    {"id": 3, "task": "Competitor landscape, positioning, and differentiation analysis", "depends_on": [1, 2], "agent": "research"},
    {"id": 4, "task": "Product blueprint and MVP scope definition", "depends_on": [1, 3], "agent": "product"},
    {"id": 5, "task": "Technical architecture and implementation stack proposal", "depends_on": [4], "agent": "engineering"},
    {"id": 6, "task": "Business model, pricing, and unit economics assumptions", "depends_on": [2, 3], "agent": "finance"},
    {"id": 7, "task": "Go-to-market launch and growth strategy", "depends_on": [3, 4, 6], "agent": "growth"},
    {"id": 8, "task": "Execution roadmap with KPI dashboard and risk register", "depends_on": [4, 5, 7], "agent": "strategy"},
    {"id": 9, "task": "Investor narrative and funding ask with milestones", "depends_on": [6, 7, 8], "agent": "writer"},
]


async def decompose_goal(llm_tool: LLMTool, normalized_goal: str) -> list[TaskItem]:
    fast_mode = os.getenv("FAST_MODE", "true").strip().lower() in {"1", "true", "yes"}
    
    # Use minimal tasks for fast mode (4 core tasks instead of 9)
    if fast_mode:
        default_fallback = MINIMAL_TASKS
        task_limit = 4
    else:
        default_fallback = DEFAULT_TASKS
        task_limit = 9
    
    prompt = TASK_DECOMPOSITION_PROMPT.format(normalized_goal=normalized_goal)
    raw_tasks: Any = await llm_tool.complete_json(prompt, fallback=default_fallback)

    if not isinstance(raw_tasks, list) or not raw_tasks:
        raw_tasks = default_fallback

    # Bound task fan-out: 4 tasks for fast mode, 9 for standard
    raw_tasks = raw_tasks[:task_limit]

    tasks: list[TaskItem] = []
    seen_ids: set[int] = set()

    for index, item in enumerate(raw_tasks, start=1):
        task_id = int(item.get("id", index)) if isinstance(item, dict) else index
        if task_id in seen_ids:
            task_id = max(seen_ids) + 1 if seen_ids else index
        seen_ids.add(task_id)

        task_text = (
            item.get("task", f"Task {task_id}") if isinstance(item, dict) else f"Task {task_id}"
        )
        depends_on = item.get("depends_on", []) if isinstance(item, dict) else []
        if not isinstance(depends_on, list):
            depends_on = []

        # Keep dependency IDs valid and pointing to previous tasks only.
        depends_on = [d for d in depends_on if isinstance(d, int) and d < task_id]

        agent = item.get("agent", "research") if isinstance(item, dict) else "research"

        tasks.append(
            TaskItem(
                id=task_id,
                task=str(task_text),
                depends_on=depends_on,
                agent=str(agent),
            )
        )

    tasks.sort(key=lambda t: t.id)
    return tasks or [
        TaskItem(id=item["id"], task=item["task"], depends_on=item["depends_on"], agent=item["agent"])
        for item in (MINIMAL_TASKS if fast_mode else DEFAULT_TASKS)
    ]

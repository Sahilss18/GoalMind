from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class TaskItem:
    id: int
    task: str
    depends_on: list[int] = field(default_factory=list)
    agent: str = "research"


@dataclass
class TraceEvent:
    timestamp: str
    phase: str
    task_id: int | None
    task: str | None
    agent: str | None
    tool: str | None
    message: str
    raw_output: Any = None
    refined_output: Any = None


@dataclass
class AgentRunState:
    run_id: str
    original_goal: str
    normalized_goal: str = ""
    success_criteria: list[str] = field(default_factory=list)
    domain: str = "general"
    tasks: list[TaskItem] = field(default_factory=list)
    results: dict[int, dict[str, Any]] = field(default_factory=dict)
    completed_tasks: set[int] = field(default_factory=set)
    trace: list[TraceEvent] = field(default_factory=list)
    final_output: dict[str, Any] = field(default_factory=dict)

    def add_trace(
        self,
        *,
        phase: str,
        message: str,
        task_id: int | None = None,
        task: str | None = None,
        agent: str | None = None,
        tool: str | None = None,
        raw_output: Any = None,
        refined_output: Any = None,
    ) -> None:
        self.trace.append(
            TraceEvent(
                timestamp=utc_now_iso(),
                phase=phase,
                task_id=task_id,
                task=task,
                agent=agent,
                tool=tool,
                message=message,
                raw_output=raw_output,
                refined_output=refined_output,
            )
        )

    def ready_tasks(self) -> list[TaskItem]:
        return [
            task
            for task in self.tasks
            if task.id not in self.completed_tasks
            and set(task.depends_on).issubset(self.completed_tasks)
        ]

    def as_trace_dicts(self) -> list[dict[str, Any]]:
        return [
            {
                "timestamp": event.timestamp,
                "phase": event.phase,
                "task_id": event.task_id,
                "task": event.task,
                "agent": event.agent,
                "tool": event.tool,
                "message": event.message,
                "raw_output": event.raw_output,
                "refined_output": event.refined_output,
            }
            for event in self.trace
        ]

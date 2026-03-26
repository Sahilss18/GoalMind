from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from agents.planner import GoalMindPlanner
from monitoring.alert_service import send_alert
from monitoring.compare_engine import compare_outputs
from monitoring.storage import (
    get_monitored_goal,
    insert_monitor_history,
    list_due_monitored_goals,
    list_monitored_goals,
    update_monitored_goal,
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _next_run_timestamp(frequency: str, base_time: datetime) -> tuple[str | None, str]:
    normalized = (frequency or "weekly").strip().lower()
    if normalized == "weekly":
        return (base_time + timedelta(days=7)).isoformat(), "active"
    if normalized == "daily":
        return (base_time + timedelta(days=1)).isoformat(), "active"
    # one_time/once modes auto-complete after first scheduled execution.
    return None, "completed"


async def run_monitoring_for_goal(monitor_id: int, planner: GoalMindPlanner) -> dict[str, Any]:
    monitor_item = get_monitored_goal(monitor_id)
    if monitor_item is None:
        return {"status": "not_found", "monitor_id": monitor_id}

    old_output = monitor_item.get("last_output_json") or {}
    result = await planner.run_with_options(goal=monitor_item["goal"], debate_mode=False)
    new_output = result.get("final_output", {})

    compare_result = await compare_outputs(planner.llm_tool, old_output, new_output)
    significant = bool(compare_result.get("significant_change", False))
    impact_level = str(compare_result.get("impact_level", "low"))
    now_dt = datetime.now(timezone.utc)
    next_run, default_status = _next_run_timestamp(monitor_item.get("frequency", "weekly"), now_dt)

    alert_payload: dict[str, Any] | None = None
    status = "no_change" if default_status == "active" else default_status
    if significant:
        status = "alert_triggered"
        if default_status == "completed":
            status = "completed_alert_triggered"
        alert_payload = send_alert(
            user_id=monitor_item["user_id"],
            goal=monitor_item["goal"],
            changes=compare_result.get("changes", []),
            impact_level=impact_level,
        )

    update_monitored_goal(
        monitor_id=monitor_id,
        new_output=new_output,
        last_run_timestamp=now_dt.isoformat(),
        status=status,
        last_alert=alert_payload,
        next_run_timestamp=next_run,
    )

    insert_monitor_history(
        monitor_id=monitor_id,
        old_output=old_output,
        new_output=new_output,
        compare_result=compare_result,
        significant_change=significant,
        impact_level=impact_level,
        alert_message=alert_payload.get("title") if alert_payload else None,
    )

    return {
        "status": status,
        "monitor_id": monitor_id,
        "next_run_timestamp": next_run,
        "compare": compare_result,
        "alert": alert_payload,
        "latest_output": new_output,
    }


async def run_all_monitored_goals(planner: GoalMindPlanner) -> list[dict[str, Any]]:
    monitored = [item for item in list_monitored_goals() if item.get("status") != "disabled"]
    results: list[dict[str, Any]] = []

    for item in monitored:
        run_result = await run_monitoring_for_goal(item["id"], planner)
        results.append(run_result)

    return results


async def run_due_monitored_goals(planner: GoalMindPlanner) -> list[dict[str, Any]]:
    due_goals = list_due_monitored_goals(_utc_now_iso())
    results: list[dict[str, Any]] = []
    for item in due_goals:
        result = await run_monitoring_for_goal(item["id"], planner)
        results.append(result)
    return results

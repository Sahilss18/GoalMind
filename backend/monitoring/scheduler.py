from __future__ import annotations

import os

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from agents.planner import GoalMindPlanner
from monitoring.monitor_controller import run_due_monitored_goals


class MonitoringScheduler:
    def __init__(self, planner: GoalMindPlanner) -> None:
        self.planner = planner
        self.scheduler = AsyncIOScheduler(timezone="UTC")
        self.started = False

    def start(self) -> None:
        if self.started:
            return

        check_interval_minutes = int(os.getenv("MONITOR_CHECK_INTERVAL_MINUTES", "1"))

        self.scheduler.add_job(
            self._scheduled_run,
            trigger="interval",
            minutes=max(check_interval_minutes, 1),
            id="monitoring_due_goal_poll",
            replace_existing=True,
            max_instances=1,
        )
        self.scheduler.start()
        self.started = True

    async def _scheduled_run(self) -> None:
        await run_due_monitored_goals(self.planner)

    def shutdown(self) -> None:
        if self.started:
            self.scheduler.shutdown(wait=False)
            self.started = False

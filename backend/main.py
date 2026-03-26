from __future__ import annotations

import asyncio
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from starlette.responses import StreamingResponse

from agents.planner import GoalMindPlanner
from clarification.clarification_controller import handle_input
from monitoring.monitor_controller import (
    run_all_monitored_goals,
    run_due_monitored_goals,
    run_monitoring_for_goal,
)
from monitoring.scheduler import MonitoringScheduler
from monitoring.storage import (
    create_monitored_goal,
    init_monitoring_storage,
    list_monitored_goals,
    list_recent_alerts,
)
from streaming.stream_manager import StreamManager
from utils.db import init_db

load_dotenv()


planner = GoalMindPlanner()
monitor_scheduler = MonitoringScheduler(planner)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    init_monitoring_storage()
    monitor_scheduler.start()
    yield
    monitor_scheduler.shutdown()


app = FastAPI(
    title="GoalMind Agent API",
    version="1.0.0",
    description="Agentic AI that thinks, plans, executes, and traces reasoning steps.",
    lifespan=lifespan,
)

origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RunAgentRequest(BaseModel):
    goal: str = Field(..., min_length=1, description="High-level user goal")
    debate_mode: bool = Field(default=False, description="Enable multi-agent debate mode")


class RunAgentResponse(BaseModel):
    run_id: str
    final_output: dict[str, Any]
    trace: list[dict[str, Any]]
    tasks: list[dict[str, Any]]


class ProcessInputRequest(BaseModel):
    user_input: str = Field(..., min_length=1, description="Raw user goal text")


class EnableMonitoringRequest(BaseModel):
    goal: str = Field(..., min_length=5)
    frequency: str = Field(default="weekly")
    user_id: str = Field(default="demo_user")
    schedule_date: str = Field(..., description="YYYY-MM-DD")
    schedule_time: str = Field(..., description="HH:MM in 24-hour format")


def _to_utc_schedule_iso(schedule_date: str, schedule_time: str) -> str:
    try:
        local_dt = datetime.strptime(f"{schedule_date} {schedule_time}", "%Y-%m-%d %H:%M")
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid date/time format. Use YYYY-MM-DD and HH:MM.",
        ) from exc

    # Treat input as local system time and persist as UTC-like offset-aware timestamp.
    local_aware = local_dt.astimezone()
    return local_aware.astimezone(timezone.utc).isoformat()


class RunMonitoringNowRequest(BaseModel):
    goal_id: int


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "name": "GoalMind Agent API",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "run_agent": "POST /run-agent",
    }


@app.get("/health")
async def health_check() -> dict[str, str]:
    provider = os.getenv("LLM_PROVIDER", "ollama")
    model = os.getenv("OLLAMA_MODEL", "") if provider == "ollama" else os.getenv("DEEPSEEK_MODEL", "")
    if provider == "openai":
        model = os.getenv("OPENAI_MODEL", "")

    return {
        "status": "ok",
        "llm_provider": provider,
        "llm_model": model,
        "fast_mode": os.getenv("FAST_MODE", "true"),
    }


@app.post("/process-input")
async def process_input(payload: ProcessInputRequest) -> dict[str, Any]:
    return await handle_input(payload.user_input)


@app.post("/run-agent", response_model=RunAgentResponse)
async def run_agent(payload: RunAgentRequest) -> dict[str, Any]:
    try:
        # Keep UI responsive when local models are slow.
        result = await asyncio.wait_for(
            planner.run_with_options(goal=payload.goal, debate_mode=payload.debate_mode),
            timeout=600,
        )
        return result
    except TimeoutError as exc:
        raise HTTPException(
            status_code=504,
            detail="Agent timed out. Try a shorter goal or switch to fast mode.",
        ) from exc


@app.post("/run-agent-stream")
async def run_agent_stream(payload: RunAgentRequest) -> StreamingResponse:
    manager = StreamManager()

    async def runner() -> None:
        try:
            result = await asyncio.wait_for(
                planner.run_with_options(
                    goal=payload.goal,
                    debate_mode=payload.debate_mode,
                    stream_callback=manager.send,
                ),
                timeout=900,
            )
            await manager.send({"agent": "system", "type": "result", "content": result})
        except Exception as exc:
            await manager.send({"agent": "system", "type": "error", "content": str(exc)})
        finally:
            await manager.close()

    asyncio.create_task(runner())
    return StreamingResponse(manager.sse_events(), media_type="text/event-stream")


@app.post("/enable-monitoring")
async def enable_monitoring(payload: EnableMonitoringRequest) -> dict[str, Any]:
    baseline = await asyncio.wait_for(
        planner.run_with_options(goal=payload.goal, debate_mode=False),
        timeout=160,
    )
    baseline_trace = baseline.get("trace", [])
    baseline_timestamp = baseline_trace[-1].get("timestamp", "") if baseline_trace else ""
    scheduled_next_run = _to_utc_schedule_iso(payload.schedule_date, payload.schedule_time)

    goal_id = create_monitored_goal(
        user_id=payload.user_id,
        goal=payload.goal,
        frequency=payload.frequency,
        next_run_timestamp=scheduled_next_run,
        baseline_output=baseline.get("final_output", {}),
        last_run_timestamp=baseline_timestamp,
    )
    return {
        "status": "monitoring_enabled",
        "goal_id": goal_id,
        "next_run_timestamp": scheduled_next_run,
        "baseline_output": baseline.get("final_output", {}),
        "baseline_trace": baseline_trace,
    }


@app.get("/monitoring-goals")
async def get_monitoring_goals() -> dict[str, Any]:
    return {"goals": list_monitored_goals()}


@app.get("/monitoring-alerts")
async def get_monitoring_alerts() -> dict[str, Any]:
    return {"alerts": list_recent_alerts()}


@app.post("/run-monitoring-now")
async def run_monitoring_now(payload: RunMonitoringNowRequest) -> dict[str, Any]:
    result = await run_monitoring_for_goal(payload.goal_id, planner)
    return result


@app.post("/run-monitoring-all")
async def run_monitoring_all() -> dict[str, Any]:
    runs = await run_all_monitored_goals(planner)
    return {"runs": runs}


@app.post("/run-monitoring-due")
async def run_monitoring_due() -> dict[str, Any]:
    runs = await run_due_monitored_goals(planner)
    return {"runs": runs}

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from utils.db import get_connection


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _ensure_column(table: str, column: str, ddl: str) -> None:
    conn = get_connection()
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    columns = {row[1] for row in rows}
    if column not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {ddl}")
        conn.commit()
    conn.close()


def init_monitoring_storage() -> None:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS monitored_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            goal TEXT NOT NULL,
            frequency TEXT NOT NULL,
            next_run_timestamp TEXT,
            last_output_json TEXT,
            last_run_timestamp TEXT,
            status TEXT DEFAULT 'active',
            last_alert_json TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS monitoring_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            monitor_id INTEGER NOT NULL,
            old_output_json TEXT,
            new_output_json TEXT,
            compare_json TEXT,
            significant_change INTEGER DEFAULT 0,
            impact_level TEXT,
            alert_message TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (monitor_id) REFERENCES monitored_goals(id)
        )
        """
    )

    conn.commit()
    conn.close()

    # Lightweight migrations for older local DBs.
    _ensure_column("monitored_goals", "next_run_timestamp", "next_run_timestamp TEXT")


def create_monitored_goal(
    user_id: str,
    goal: str,
    frequency: str,
    next_run_timestamp: str,
    baseline_output: dict[str, Any],
    last_run_timestamp: str,
) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO monitored_goals (
            user_id,
            goal,
            frequency,
            next_run_timestamp,
            last_output_json,
            last_run_timestamp,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            goal,
            frequency,
            next_run_timestamp,
            json.dumps(baseline_output),
            last_run_timestamp,
            utc_now_iso(),
        ),
    )
    monitor_id = int(cursor.lastrowid)
    conn.commit()
    conn.close()
    return monitor_id


def get_monitored_goal(monitor_id: int) -> dict[str, Any] | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM monitored_goals WHERE id = ?", (monitor_id,)).fetchone()
    conn.close()
    if row is None:
        return None
    item = dict(row)
    item["last_output_json"] = json.loads(item["last_output_json"]) if item.get("last_output_json") else {}
    item["last_alert_json"] = json.loads(item["last_alert_json"]) if item.get("last_alert_json") else None
    return item


def list_monitored_goals() -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM monitored_goals ORDER BY updated_at DESC, id DESC"
    ).fetchall()
    conn.close()

    goals: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        item["last_output_json"] = json.loads(item["last_output_json"]) if item.get("last_output_json") else {}
        item["last_alert_json"] = json.loads(item["last_alert_json"]) if item.get("last_alert_json") else None
        goals.append(item)
    return goals


def update_monitored_goal(
    monitor_id: int,
    new_output: dict[str, Any],
    last_run_timestamp: str,
    status: str,
    last_alert: dict[str, Any] | None,
    next_run_timestamp: str | None,
) -> None:
    conn = get_connection()
    conn.execute(
        """
        UPDATE monitored_goals
        SET last_output_json = ?,
            last_run_timestamp = ?,
            next_run_timestamp = ?,
            status = ?,
            last_alert_json = ?,
            updated_at = ?
        WHERE id = ?
        """,
        (
            json.dumps(new_output),
            last_run_timestamp,
            next_run_timestamp,
            status,
            json.dumps(last_alert) if last_alert is not None else None,
            utc_now_iso(),
            monitor_id,
        ),
    )
    conn.commit()
    conn.close()


def insert_monitor_history(
    monitor_id: int,
    old_output: dict[str, Any],
    new_output: dict[str, Any],
    compare_result: dict[str, Any],
    significant_change: bool,
    impact_level: str,
    alert_message: str | None,
) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO monitoring_history (
            monitor_id,
            old_output_json,
            new_output_json,
            compare_json,
            significant_change,
            impact_level,
            alert_message
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            monitor_id,
            json.dumps(old_output),
            json.dumps(new_output),
            json.dumps(compare_result),
            1 if significant_change else 0,
            impact_level,
            alert_message,
        ),
    )
    conn.commit()
    conn.close()


def list_recent_alerts(limit: int = 25) -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT h.*, g.goal
        FROM monitoring_history h
        JOIN monitored_goals g ON g.id = h.monitor_id
        WHERE h.significant_change = 1
        ORDER BY h.created_at DESC, h.id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()

    alerts: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        item["compare_json"] = json.loads(item["compare_json"]) if item.get("compare_json") else {}
        item["old_output_json"] = json.loads(item["old_output_json"]) if item.get("old_output_json") else {}
        item["new_output_json"] = json.loads(item["new_output_json"]) if item.get("new_output_json") else {}
        alerts.append(item)
    return alerts


def list_due_monitored_goals(now_iso: str) -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT *
        FROM monitored_goals
        WHERE status = 'active'
          AND next_run_timestamp IS NOT NULL
          AND next_run_timestamp <= ?
        ORDER BY next_run_timestamp ASC, id ASC
        """,
        (now_iso,),
    ).fetchall()
    conn.close()

    goals: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        item["last_output_json"] = json.loads(item["last_output_json"]) if item.get("last_output_json") else {}
        item["last_alert_json"] = json.loads(item["last_alert_json"]) if item.get("last_alert_json") else None
        goals.append(item)
    return goals

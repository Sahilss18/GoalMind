import { useState } from "react";

const DEMO_PROMPT = "Validate my AI startup idea";

function getTodayLocalDate() {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function getNextHourLocalTime() {
  const now = new Date();
  now.setHours(now.getHours() + 1, 0, 0, 0);
  const hh = String(now.getHours()).padStart(2, "0");
  const mm = String(now.getMinutes()).padStart(2, "0");
  return `${hh}:${mm}`;
}

export default function GoalInput({
  goal,
  onGoalChange,
  onRun,
  loading,
  debateMode,
  onDebateModeChange,
  monitoringMode,
  onMonitoringModeChange,
}) {
  const [scheduleDate, setScheduleDate] = useState(getTodayLocalDate());
  const [scheduleTime, setScheduleTime] = useState(getNextHourLocalTime());

  return (
    <section className="rounded-2xl bg-surface p-6 shadow-soft animate-rise">
      <div className="mb-4 flex items-center justify-between gap-2">
        <h2 className="font-heading text-xl text-ink">Goal Intake</h2>
        <button
          type="button"
          onClick={() => onGoalChange(DEMO_PROMPT)}
          className="rounded-md border border-ink/20 px-3 py-1 text-sm text-ink hover:bg-mist"
        >
          Use demo
        </button>
      </div>

      <textarea
        value={goal}
        onChange={(event) => onGoalChange(event.target.value)}
        placeholder="Describe your high-level goal..."
        rows={5}
        className="w-full resize-none rounded-xl border border-ink/20 bg-white p-4 text-base text-ink outline-none transition focus:border-ocean focus:ring-2 focus:ring-ocean/20"
      />

      <div className="mt-4 flex items-center justify-between gap-3">
        <div>
          <p className="text-sm text-ink/70">Example: Analyze my startup idea</p>
          <label className="mt-2 flex cursor-pointer items-center gap-2 text-sm text-ink/80">
            <input
              type="checkbox"
              checked={debateMode}
              onChange={(event) => onDebateModeChange(event.target.checked)}
              className="h-4 w-4 rounded border-ink/30 text-ocean focus:ring-ocean"
            />
            Enable Debate Mode
          </label>
          <label className="mt-2 flex cursor-pointer items-center gap-2 text-sm text-ink/80">
            <input
              type="checkbox"
              checked={monitoringMode}
              onChange={(event) => onMonitoringModeChange(event.target.checked)}
              className="h-4 w-4 rounded border-ink/30 text-ocean focus:ring-ocean"
            />
            Enable Monitoring
          </label>
        </div>
        <button
          type="button"
          onClick={() => onRun(goal, debateMode, { scheduleDate, scheduleTime })}
          disabled={loading || !goal.trim()}
          className="rounded-xl bg-ocean px-5 py-2.5 font-medium text-white transition hover:bg-teal-700 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {loading ? "Agent running..." : "Run Agent"}
        </button>
      </div>

      {monitoringMode && (
        <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
          <label className="text-sm text-ink/80">
            Monitoring Date
            <input
              type="date"
              value={scheduleDate}
              onChange={(event) => setScheduleDate(event.target.value)}
              className="mt-1 w-full rounded-lg border border-ink/20 px-3 py-2 text-sm"
            />
          </label>
          <label className="text-sm text-ink/80">
            Monitoring Time
            <input
              type="time"
              value={scheduleTime}
              onChange={(event) => setScheduleTime(event.target.value)}
              className="mt-1 w-full rounded-lg border border-ink/20 px-3 py-2 text-sm"
            />
          </label>
        </div>
      )}
    </section>
  );
}

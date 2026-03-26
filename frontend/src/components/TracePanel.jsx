import { useMemo } from "react";

import InteractiveContentCard from "./InteractiveContentCard";

function formatPhase(phase) {
  return phase
    .split("_")
    .map((word) => word[0].toUpperCase() + word.slice(1))
    .join(" ");
}

export default function TracePanel({ trace, loading }) {
  const phaseSummary = useMemo(() => {
    const map = new Map();
    for (const item of trace || []) {
      const key = formatPhase(item.phase || "unknown");
      map.set(key, (map.get(key) || 0) + 1);
    }
    const entries = [...map.entries()].map(([label, value]) => ({ label, value }));
    const max = entries.length ? Math.max(...entries.map((entry) => entry.value)) : 1;
    return { entries, max };
  }, [trace]);

  return (
    <section className="rounded-2xl bg-surface p-6 shadow-soft animate-rise">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="font-heading text-xl text-ink">Agent Trace Timeline</h2>
        {loading && <span className="text-sm text-ocean">Running...</span>}
      </div>

      {!trace?.length && <p className="text-ink/70">No trace yet.</p>}

      {!!trace?.length && (
        <div className="space-y-4">
          <div className="rounded-xl border border-ink/10 bg-white p-3">
            <h3 className="font-heading text-base text-ink">Phase Distribution</h3>
            <div className="mt-2 space-y-2">
              {phaseSummary.entries.map((entry) => (
                <div key={entry.label}>
                  <div className="mb-1 flex justify-between text-xs text-ink/70">
                    <span>{entry.label}</span>
                    <span>{entry.value}</span>
                  </div>
                  <div className="h-2 rounded bg-mist">
                    <div
                      className="h-2 rounded bg-coral"
                      style={{ width: `${Math.max(14, (entry.value / phaseSummary.max) * 100)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <ol className="relative border-l border-ink/15 pl-5">
            {trace.map((item, index) => (
              <li key={`${item.timestamp}-${index}`} className="mb-5 ml-1">
                <span className="absolute -left-[7px] mt-1.5 h-3 w-3 rounded-full bg-ocean" />
                <InteractiveContentCard
                  title={`${formatPhase(item.phase || "unknown")}${item.task_id ? ` | Task ${item.task_id}` : ""}`}
                  content={{
                    message: item.message,
                    task: item.task,
                    tool: item.tool,
                    agent: item.agent,
                    timestamp: item.timestamp,
                  }}
                  accent="ocean"
                />
              </li>
            ))}
          </ol>
        </div>
      )}
    </section>
  );
}

export default function MonitoringPanel({ goals, alerts, onRunNow, refreshing }) {
  return (
    <section className="rounded-2xl bg-surface p-6 shadow-soft animate-rise">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="font-heading text-xl text-ink">Monitoring Dashboard</h2>
        {refreshing && <span className="text-sm text-ink/60">Updating...</span>}
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="rounded-xl border border-ink/10 p-4">
          <h3 className="font-heading text-lg text-ink">Active Goals</h3>
          {!goals.length && <p className="mt-2 text-sm text-ink/70">No monitored goals yet.</p>}
          {!!goals.length && (
            <ul className="mt-3 space-y-3">
              {goals.map((goal) => (
                <li key={goal.id} className="rounded-lg border border-ink/10 p-3">
                  <p className="text-sm font-medium text-ink">{goal.goal}</p>
                  <p className="mt-1 text-xs text-ink/70">
                    Last run: {goal.last_run_timestamp || "n/a"}
                  </p>
                  <p className="mt-1 text-xs text-ink/70">
                    Next run: {goal.next_run_timestamp || "n/a"} | Status: {goal.status}
                  </p>
                  <button
                    type="button"
                    onClick={() => onRunNow(goal.id)}
                    className="mt-2 rounded-md bg-ink px-3 py-1 text-xs text-white"
                  >
                    Run Now
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="rounded-xl border border-red-200 bg-red-50 p-4">
          <h3 className="font-heading text-lg text-red-800">Alerts</h3>
          {!alerts.length && <p className="mt-2 text-sm text-red-700">No significant changes detected.</p>}
          {!!alerts.length && (
            <ul className="mt-3 space-y-3">
              {alerts.map((alert) => (
                <li key={alert.id} className="rounded-lg border border-red-200 bg-white p-3">
                  <p className="text-sm font-medium text-red-800">{alert.goal}</p>
                  <p className="text-xs text-red-700">Impact: {alert.impact_level}</p>
                  <ul className="mt-2 list-disc pl-5 text-xs text-red-700">
                    {(alert.compare_json?.changes || []).map((change, idx) => (
                      <li key={`${alert.id}-${idx}`}>{change}</li>
                    ))}
                  </ul>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  );
}

import { useEffect, useMemo, useState } from "react";
import DebatePanel from "../components/DebatePanel";
import GoalInput from "../components/GoalInput";
import InteractiveContentCard from "../components/InteractiveContentCard";
import MonitoringPanel from "../components/MonitoringPanel";
import OutputPanel from "../components/OutputPanel";
import SuggestionPopup from "../components/SuggestionPopup";
import TracePanel from "../components/TracePanel";
import {
  enableMonitoring,
  getMonitoringAlerts,
  getMonitoringGoals,
  processInput,
  runAgent,
  runAgentStream,
  runMonitoringNow,
} from "../lib/api";

const EMPTY_DEBATE = {
  optimist: "",
  skeptic: "",
  realist: "",
  synthesizer: "",
  optimistFinal: false,
  skepticFinal: false,
  realistFinal: false,
  synthesizerFinal: false,
};

export default function Home() {
  const [goalText, setGoalText] = useState("Validate my AI startup idea");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [trace, setTrace] = useState([]);
  const [output, setOutput] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [debateMode, setDebateMode] = useState(false);
  const [monitoringMode, setMonitoringMode] = useState(false);
  const [debate, setDebate] = useState(EMPTY_DEBATE);
  const [monitoringGoals, setMonitoringGoals] = useState([]);
  const [monitoringAlerts, setMonitoringAlerts] = useState([]);
  const [monitoringRefreshing, setMonitoringRefreshing] = useState(false);
  const [showSuggestionPopup, setShowSuggestionPopup] = useState(false);
  const [clarificationQuestion, setClarificationQuestion] = useState("");
  const [clarificationOptions, setClarificationOptions] = useState([]);
  const [pendingRun, setPendingRun] = useState(null);

  const executeWithStreamFallback = async (goal) => {
    try {
      return await runAgent(goal, false);
    } catch (primaryError) {
      const looksLikeTimeout = /timeout|timed out|aborted/i.test(primaryError?.message || "");
      if (!looksLikeTimeout) {
        throw primaryError;
      }

      let streamResult = null;
      let streamError = "";
      await runAgentStream(goal, false, (event) => {
        if (event.type === "result") {
          streamResult = event.content || {};
          return;
        }
        if (event.type === "error") {
          streamError = event.content || "Stream fallback failed";
        }
      });

      if (streamError) {
        throw new Error(streamError);
      }
      if (!streamResult) {
        throw new Error("Stream fallback finished without a result");
      }
      return streamResult;
    }
  };

  useEffect(() => {
    if (!loading) {
      setElapsedSeconds(0);
      return;
    }

    const timer = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);

    return () => clearInterval(timer);
  }, [loading]);

  const stepSummary = useMemo(() => {
    if (!trace.length) return "No execution yet.";
    const latest = trace[trace.length - 1];
    return `Step ${trace.length}: ${latest.phase}`;
  }, [trace]);

  const refreshMonitoringData = async () => {
    setMonitoringRefreshing(true);
    try {
      const [goals, alerts] = await Promise.all([getMonitoringGoals(), getMonitoringAlerts()]);
      setMonitoringGoals(goals.goals || []);
      setMonitoringAlerts(alerts.alerts || []);
    } catch {
      // Dashboard fetch failures should not block primary flow.
    } finally {
      setMonitoringRefreshing(false);
    }
  };

  useEffect(() => {
    refreshMonitoringData();
  }, []);

  const handleRunAgent = async (goal, shouldDebate, monitoringSchedule = {}, skipClarification = false) => {
    setLoading(true);
    setError("");
    setTrace([]);
    setOutput(null);
    setTasks([]);
    setDebate(EMPTY_DEBATE);

    try {
      if (!skipClarification) {
        const clarification = await processInput(goal);
        if (clarification.status === "needs_clarification") {
          setClarificationQuestion(clarification.question || "Please refine your goal.");
          setClarificationOptions(clarification.options || []);
          setPendingRun({ shouldDebate, monitoringSchedule, originalGoal: goal });
          setShowSuggestionPopup(true);
          return;
        }

        if (clarification.status === "proceed" && clarification.goal) {
          goal = clarification.goal;
          setGoalText(goal);
        }
      }

      if (shouldDebate) {
        await runAgentStream(goal, true, (event) => {
          if (event.type === "partial") {
            const key = event.agent;
            if (["optimist", "skeptic", "realist", "synthesizer"].includes(key)) {
              setDebate((prev) => ({ ...prev, [key]: `${prev[key]}${event.content}` }));
            }
            return;
          }

          if (event.type === "final") {
            const key = event.agent;
            if (key === "optimist" || key === "skeptic" || key === "realist") {
              setDebate((prev) => ({
                ...prev,
                [key]: typeof event.content === "string" ? event.content : JSON.stringify(event.content, null, 2),
                [`${key}Final`]: true,
              }));
            }
            if (key === "synthesizer") {
              setDebate((prev) => ({
                ...prev,
                synthesizer:
                  typeof event.content === "string" ? event.content : JSON.stringify(event.content, null, 2),
                synthesizerFinal: true,
              }));
            }
            return;
          }

          if (event.type === "result") {
            const result = event.content || {};
            setTrace(result.trace || []);
            setOutput(result.final_output || null);
            setTasks(result.tasks || []);
            return;
          }

          if (event.type === "error") {
            setError(event.content || "Stream failed");
          }
        });
      } else {
        if (monitoringMode) {
          const monitored = await enableMonitoring(
            goal,
            "weekly",
            monitoringSchedule.scheduleDate,
            monitoringSchedule.scheduleTime
          );
          setTrace(monitored.baseline_trace || []);
          setOutput(monitored.baseline_output || null);
          setTasks([]);
          await refreshMonitoringData();
        } else {
          const result = await executeWithStreamFallback(goal);
          setTrace(result.trace || []);
          setOutput(result.final_output || null);
          setTasks(result.tasks || []);
        }
      }
    } catch (err) {
      setError(err.message || "Agent execution failed");
    } finally {
      setLoading(false);
    }
  };

  const handleRunMonitoringNow = async (goalId) => {
    setLoading(true);
    setError("");
    try {
      const result = await runMonitoringNow(goalId);
      if (result?.alert?.changes?.length) {
        setError(`Alert: ${result.alert.changes.join("; ")}`);
      }
      await refreshMonitoringData();
    } catch (err) {
      setError(err.message || "Failed to run monitoring");
    } finally {
      setLoading(false);
    }
  };

  const handleSuggestionSelect = async (option) => {
    setShowSuggestionPopup(false);
    setGoalText(option);
    const runConfig = pendingRun || { shouldDebate: debateMode, monitoringSchedule: {} };
    setPendingRun(null);
    await handleRunAgent(option, runConfig.shouldDebate, runConfig.monitoringSchedule, false);
  };

  const handleRunAnyway = async () => {
    const runConfig = pendingRun || { shouldDebate: debateMode, monitoringSchedule: {}, originalGoal: goalText };
    setShowSuggestionPopup(false);
    setPendingRun(null);
    await handleRunAgent(runConfig.originalGoal || goalText, runConfig.shouldDebate, runConfig.monitoringSchedule, true);
  };

  return (
    <main className="min-h-screen bg-gradient-to-br from-[#f2fbfa] via-[#f7fdfc] to-[#ffeedd] pb-10">
      <div className="mx-auto max-w-7xl px-4 pt-8 sm:px-6 lg:px-8">
        <header className="mb-6 rounded-3xl bg-ink px-6 py-8 text-mist shadow-soft">
          <p className="text-xs uppercase tracking-[0.2em] text-mist/70">Agentic AI Dashboard</p>
          <h1 className="mt-2 font-heading text-4xl sm:text-5xl">GoalMind</h1>
          <p className="mt-3 max-w-3xl text-sm text-mist/85 sm:text-base">
            Autonomous AI that thinks, plans, executes tasks with tool selection, and returns a full reasoning trace.
          </p>
        </header>

        {error && <div className="mb-4 rounded-xl border border-red-200 bg-red-50 p-3 text-red-700">{error}</div>}

        <div className="mb-4 rounded-xl border border-ocean/20 bg-white/80 px-4 py-2 text-sm text-ink/80">
          {loading ? `Agent is executing tasks... ${elapsedSeconds}s elapsed` : stepSummary}
        </div>

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
          <div className="space-y-6 xl:col-span-1">
            <GoalInput
              goal={goalText}
              onGoalChange={setGoalText}
              onRun={handleRunAgent}
              loading={loading}
              debateMode={debateMode}
              onDebateModeChange={setDebateMode}
              monitoringMode={monitoringMode}
              onMonitoringModeChange={setMonitoringMode}
            />
            <section className="rounded-2xl bg-surface p-6 shadow-soft">
              <h2 className="font-heading text-xl text-ink">Task Graph</h2>
              {!tasks.length && <p className="mt-3 text-ink/70">Tasks appear after decomposition.</p>}
              {!!tasks.length && (
                <ul className="mt-3 space-y-2 text-sm text-ink/90">
                  {tasks.map((task) => (
                    <li key={task.id}>
                      <InteractiveContentCard
                        title={`Task ${task.id}`}
                        content={{
                          task: task.task,
                          agent: task.agent,
                          depends_on: task.depends_on?.length ? task.depends_on : ["None"],
                        }}
                        accent="ocean"
                      />
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </div>

          <div className="space-y-6 xl:col-span-2">
            <MonitoringPanel
              goals={monitoringGoals}
              alerts={monitoringAlerts}
              onRunNow={handleRunMonitoringNow}
              refreshing={monitoringRefreshing}
            />
            <DebatePanel debate={debate} loading={loading} debateMode={debateMode} />
            <OutputPanel output={output} tasks={tasks} trace={trace} />
            <TracePanel trace={trace} loading={loading} />
          </div>
        </div>
      </div>

      <SuggestionPopup
        open={showSuggestionPopup}
        input={goalText}
        question={clarificationQuestion}
        options={clarificationOptions}
        onClose={() => {
          setShowSuggestionPopup(false);
          setPendingRun(null);
        }}
        onSelect={handleSuggestionSelect}
        onRunAnyway={handleRunAnyway}
      />
    </main>
  );
}

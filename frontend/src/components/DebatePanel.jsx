import AgentCard from "./AgentCard";
import InteractiveContentCard from "./InteractiveContentCard";

export default function DebatePanel({ debate, loading, debateMode }) {
  if (!debateMode) return null;

  const streamStatus = loading ? "Live debate in progress" : "Debate idle";

  return (
    <section className="rounded-2xl bg-surface p-6 shadow-soft animate-rise">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="font-heading text-xl text-ink">Live Debate</h2>
        <span className="text-sm text-ink/70">{streamStatus}</span>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <AgentCard
          name="Optimist"
          colorClass="text-green-700"
          content={debate.optimist}
          isStreaming={loading && !debate.optimistFinal}
        />
        <AgentCard
          name="Skeptic"
          colorClass="text-red-700"
          content={debate.skeptic}
          isStreaming={loading && !debate.skepticFinal}
        />
        <AgentCard
          name="Realist"
          colorClass="text-blue-700"
          content={debate.realist}
          isStreaming={loading && !debate.realistFinal}
        />
      </div>

      <div className="mt-4">
        <InteractiveContentCard
          title="Synthesizer Model"
          content={{
            status: loading && !debate.synthesizerFinal ? "typing" : "ready",
            synthesis: debate.synthesizer || "Final synthesis will appear here.",
          }}
          accent="coral"
        />
      </div>
    </section>
  );
}

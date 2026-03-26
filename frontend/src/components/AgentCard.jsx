import InteractiveContentCard from "./InteractiveContentCard";

export default function AgentCard({ name, colorClass, content, isStreaming }) {
  const payload = {
    agent: name,
    status: isStreaming ? "typing" : "done",
    response: content || "Waiting for agent response...",
  };

  return (
    <div>
      <div className="mb-2 flex items-center justify-between">
        <h3 className={`font-heading text-lg ${colorClass}`}>{name}</h3>
        {isStreaming && <span className="animate-pulse text-xs text-ink/60">typing...</span>}
      </div>
      <InteractiveContentCard title={`${name} Model`} content={payload} accent="mint" />
    </div>
  );
}

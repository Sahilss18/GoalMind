import InteractiveContentCard from "./InteractiveContentCard";

const SECTION_LAYOUT = [
  {
    title: "Founder Narrative",
    keys: ["Problem Statement", "Customer Persona", "Value Proposition", "Positioning", "Recommendation"],
    accent: "coral",
  },
  {
    title: "Market & Competition",
    keys: ["Market Analysis", "TAM_SAM_SOM", "Competitor Landscape"],
    accent: "ocean",
  },
  {
    title: "Product Build",
    keys: ["Product Blueprint", "MVP Scope", "Technical Architecture"],
    accent: "mint",
  },
  {
    title: "Growth Engine",
    keys: ["Go-To-Market", "Growth Strategy", "Execution Roadmap 30-60-90", "KPI Dashboard"],
    accent: "ocean",
  },
  {
    title: "Business & Investment",
    keys: ["Business Model", "Revenue Model", "Unit Economics", "Risk Register", "Investor Narrative", "Funding Ask"],
    accent: "coral",
  },
];

function getCoverageScore(sections) {
  const quickRequired = [
    "Problem Statement",
    "Value Proposition",
    "Customer Persona",
    "Market Opportunity",
    "Product Blueprint",
    "Go-To-Market",
    "Unit Economics",
    "Investor Narrative",
    "Funding Ask",
    "Next Steps",
  ];
  const fullRequired = SECTION_LAYOUT.flatMap((group) => group.keys);
  const useQuickSchema = quickRequired.some((key) => key in sections) && !fullRequired.some((key) => key in sections);
  const required = useQuickSchema ? quickRequired : fullRequired;
  const present = required.filter((key) => sections[key] !== undefined && sections[key] !== null && sections[key] !== "");
  return { present: present.length, total: required.length };
}

export default function OutputPanel({ output, tasks = [], trace = [] }) {
  const sections = output?.sections || {};
  const coverage = getCoverageScore(sections);
  const completionPct = Math.round((coverage.present / Math.max(1, coverage.total)) * 100);

  const handleExportPdf = () => {
    window.print();
  };

  return (
    <section className="rounded-2xl bg-surface p-6 shadow-soft animate-rise">
      <div className="mb-4 flex items-center justify-between gap-2">
        <h2 className="font-heading text-xl text-ink">Structured Output</h2>
        <button
          type="button"
          onClick={handleExportPdf}
          disabled={!output}
          className="rounded-md bg-coral px-3 py-1.5 text-sm font-medium text-white disabled:opacity-50"
        >
          Export PDF
        </button>
      </div>

      {!output && <p className="text-ink/70">Run the agent to generate output.</p>}

      {output && (
        <div className="space-y-4">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <div className="rounded-xl border border-ink/10 bg-white p-3">
              <p className="text-xs uppercase tracking-wide text-ink/60">Build Coverage</p>
              <p className="mt-1 font-heading text-2xl text-ink">{completionPct}%</p>
              <p className="text-xs text-ink/70">{coverage.present}/{coverage.total} core boxes ready</p>
            </div>
            <div className="rounded-xl border border-ink/10 bg-white p-3">
              <p className="text-xs uppercase tracking-wide text-ink/60">Execution Tasks</p>
              <p className="mt-1 font-heading text-2xl text-ink">{tasks.length}</p>
              <p className="text-xs text-ink/70">Autonomous work packages generated</p>
            </div>
            <div className="rounded-xl border border-ink/10 bg-white p-3">
              <p className="text-xs uppercase tracking-wide text-ink/60">Reasoning Events</p>
              <p className="mt-1 font-heading text-2xl text-ink">{trace.length}</p>
              <p className="text-xs text-ink/70">Trace points logged during execution</p>
            </div>
          </div>

          <InteractiveContentCard title="Founder Summary" content={output.summary || ""} accent="coral" />

          {SECTION_LAYOUT.map((group) => (
            <section key={group.title} className="rounded-xl border border-ink/10 bg-white p-4">
              <div className="mb-3 flex items-center justify-between">
                <h3 className="font-heading text-lg text-ink">{group.title}</h3>
                <span className="text-xs text-ink/60">{group.keys.length} detailed boxes</span>
              </div>

              <div className="grid grid-cols-1 gap-3 lg:grid-cols-2">
                {group.keys.map((key) => (
                  <InteractiveContentCard
                    key={key}
                    title={key}
                    content={sections[key] ?? "Section pending generation for this run."}
                    accent={group.accent}
                  />
                ))}
              </div>
            </section>
          ))}

          {Object.entries(sections)
            .filter(([key]) => !SECTION_LAYOUT.some((group) => group.keys.includes(key)))
            .map(([title, value]) => (
              <InteractiveContentCard key={title} title={title} content={value} accent="ocean" />
            ))}

          <InteractiveContentCard title="Full Output Model" content={output} accent="mint" />
        </div>
      )}
    </section>
  );
}

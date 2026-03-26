import { useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

function getTopWords(text) {
  const words = (text.toLowerCase().match(/[a-z0-9']+/g) || []).filter((w) => w.length > 3);
  const freq = new Map();
  for (const word of words) {
    freq.set(word, (freq.get(word) || 0) + 1);
  }
  const top = [...freq.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5)
    .map(([label, value]) => ({ label, value }));
  return top;
}

function renderReadable(content) {
  if (typeof content === "string") {
    return <p className="whitespace-pre-wrap text-sm text-ink/90">{content}</p>;
  }

  if (Array.isArray(content)) {
    return (
      <div className="space-y-2">
        {content.map((item, index) => (
          <div key={index} className="rounded-lg border border-ink/10 bg-white p-2 text-sm text-ink/90">
            {typeof item === "string" ? item : JSON.stringify(item, null, 2)}
          </div>
        ))}
      </div>
    );
  }

  if (content && typeof content === "object") {
    return (
      <dl className="grid grid-cols-1 gap-2 sm:grid-cols-2">
        {Object.entries(content).map(([key, value]) => (
          <div key={key} className="rounded-lg border border-ink/10 bg-white p-2">
            <dt className="text-xs uppercase tracking-wide text-ink/60">{key}</dt>
            <dd className="mt-1 text-sm text-ink/90 whitespace-pre-wrap break-words">
              {typeof value === "string" ? value : JSON.stringify(value, null, 2)}
            </dd>
          </div>
        ))}
      </dl>
    );
  }

  return <p className="text-sm text-ink/70">No content available.</p>;
}

export default function InteractiveContentCard({ title, content, accent = "ocean" }) {
  const [viewMode, setViewMode] = useState("readable");
  const [expanded, setExpanded] = useState(false);
  const [fullScreen, setFullScreen] = useState(false);

  const text = useMemo(() => {
    if (typeof content === "string") return content;
    try {
      return JSON.stringify(content);
    } catch {
      return "";
    }
  }, [content]);

  const metrics = useMemo(() => {
    const words = text.match(/[A-Za-z0-9']+/g) || [];
    const sentences = text.split(/[.!?]+/).filter(Boolean);
    const chars = text.length;
    const keys = content && typeof content === "object" && !Array.isArray(content) ? Object.keys(content).length : 0;
    const items = Array.isArray(content) ? content.length : 0;
    return { words: words.length, sentences: sentences.length, chars, keys, items };
  }, [text, content]);

  const topWords = useMemo(() => getTopWords(text), [text]);
  const maxTop = topWords.length ? Math.max(...topWords.map((entry) => entry.value)) : 1;

  const shapeData = useMemo(() => {
    const list = [
      { name: "Words", value: metrics.words },
      { name: "Sentences", value: metrics.sentences },
      { name: "Keys", value: metrics.keys },
      { name: "Items", value: metrics.items },
    ].filter((item) => item.value > 0);
    return list.length ? list : [{ name: "Words", value: 1 }];
  }, [metrics]);

  const cardMaxClass = expanded ? "max-h-[46rem]" : "max-h-80";
  const accentMap = {
    ocean: "border-ocean/30",
    coral: "border-coral/30",
    mint: "border-emerald-300",
  };
  const chartColors = ["#1F7A8C", "#EE6C4D", "#16A34A", "#F59E0B", "#6B7280"];

  const renderVisual = () => (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-5">
        <div className="rounded-lg bg-mist p-2 text-center">
          <p className="text-[11px] text-ink/70">Words</p>
          <p className="font-heading text-lg text-ink">{metrics.words}</p>
        </div>
        <div className="rounded-lg bg-mist p-2 text-center">
          <p className="text-[11px] text-ink/70">Sentences</p>
          <p className="font-heading text-lg text-ink">{metrics.sentences}</p>
        </div>
        <div className="rounded-lg bg-mist p-2 text-center">
          <p className="text-[11px] text-ink/70">Chars</p>
          <p className="font-heading text-lg text-ink">{metrics.chars}</p>
        </div>
        <div className="rounded-lg bg-mist p-2 text-center">
          <p className="text-[11px] text-ink/70">Keys</p>
          <p className="font-heading text-lg text-ink">{metrics.keys}</p>
        </div>
        <div className="rounded-lg bg-mist p-2 text-center">
          <p className="text-[11px] text-ink/70">Items</p>
          <p className="font-heading text-lg text-ink">{metrics.items}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="rounded-lg border border-ink/10 bg-white p-3">
          <h4 className="mb-2 text-xs uppercase tracking-wide text-ink/60">Top Terms</h4>
          {!topWords.length && <p className="text-sm text-ink/60">Not enough text for term analysis.</p>}
          {!!topWords.length && (
            <div className="h-52 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={topWords} margin={{ top: 4, right: 8, left: -10, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#dce8ee" />
                  <XAxis dataKey="label" interval={0} angle={-20} textAnchor="end" height={42} tick={{ fontSize: 10 }} />
                  <YAxis tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="value" radius={[6, 6, 0, 0]} fill="#1F7A8C" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="rounded-lg border border-ink/10 bg-white p-3">
          <h4 className="mb-2 text-xs uppercase tracking-wide text-ink/60">Content Shape</h4>
          <div className="h-52 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={shapeData} dataKey="value" nameKey="name" innerRadius={48} outerRadius={78} paddingAngle={2}>
                  {shapeData.map((entry, index) => (
                    <Cell key={entry.name} fill={chartColors[index % chartColors.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {!!topWords.length && (
        <div>
          <h4 className="text-xs uppercase tracking-wide text-ink/60">Normalized Term Strength</h4>
          <div className="mt-2 space-y-2">
            {topWords.map((entry) => (
              <div key={entry.label}>
                <div className="mb-1 flex justify-between text-xs text-ink/70">
                  <span>{entry.label}</span>
                  <span>{entry.value}</span>
                </div>
                <div className="h-2 rounded bg-mist">
                  <div className="h-2 rounded bg-ocean" style={{ width: `${Math.max(12, (entry.value / maxTop) * 100)}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );

  return (
    <>
      <article className={`rounded-xl border ${accentMap[accent] || "border-ink/15"} bg-white p-4 shadow-sm`}>
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h3 className="font-heading text-base text-ink">{title}</h3>
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <button
            type="button"
            onClick={() => setViewMode("readable")}
            className={`rounded px-2 py-1 ${viewMode === "readable" ? "bg-ocean text-white" : "bg-mist text-ink/80"}`}
          >
            Readable
          </button>
          <button
            type="button"
            onClick={() => setViewMode("visual")}
            className={`rounded px-2 py-1 ${viewMode === "visual" ? "bg-ocean text-white" : "bg-mist text-ink/80"}`}
          >
            Visual
          </button>
          <button
            type="button"
            onClick={() => setViewMode("json")}
            className={`rounded px-2 py-1 ${viewMode === "json" ? "bg-ocean text-white" : "bg-mist text-ink/80"}`}
          >
            JSON
          </button>
          <button
            type="button"
            onClick={async () => {
              try {
                await navigator.clipboard.writeText(typeof content === "string" ? content : JSON.stringify(content, null, 2));
              } catch {
                // Clipboard permission may be blocked by browser context.
              }
            }}
            className="rounded bg-ink/5 px-2 py-1 text-ink/80"
          >
            Copy
          </button>
          <button
            type="button"
            onClick={() => setFullScreen(true)}
            className="rounded bg-ink/5 px-2 py-1 text-ink/80"
          >
            Fullscreen
          </button>
          <button
            type="button"
            onClick={() => setExpanded((prev) => !prev)}
            className="rounded bg-ink/5 px-2 py-1 text-ink/80"
          >
            {expanded ? "Collapse" : "Expand"}
          </button>
        </div>
      </div>

      <div className={`${cardMaxClass} overflow-auto pr-1`}>
        {viewMode === "readable" && renderReadable(content)}

        {viewMode === "json" && (
          <pre className="rounded-lg bg-ink p-3 text-xs text-mist whitespace-pre-wrap break-words">
            {JSON.stringify(content, null, 2)}
          </pre>
        )}

        {viewMode === "visual" && renderVisual()}
      </div>
      </article>

      {fullScreen && (
        <div className="fixed inset-0 z-[70] flex items-start justify-center bg-ink/70 px-4 py-6">
          <div className="max-h-[92vh] w-full max-w-6xl overflow-hidden rounded-2xl border border-white/20 bg-white shadow-2xl">
            <div className="flex items-center justify-between border-b border-ink/10 px-4 py-3">
              <h3 className="font-heading text-lg text-ink">{title} - Full View</h3>
              <div className="flex items-center gap-2 text-xs">
                <button type="button" onClick={() => setViewMode("readable")} className="rounded bg-mist px-2 py-1 text-ink/80">Readable</button>
                <button type="button" onClick={() => setViewMode("visual")} className="rounded bg-mist px-2 py-1 text-ink/80">Visual</button>
                <button type="button" onClick={() => setViewMode("json")} className="rounded bg-mist px-2 py-1 text-ink/80">JSON</button>
                <button
                  type="button"
                  onClick={() => setFullScreen(false)}
                  className="rounded bg-coral px-3 py-1 text-white"
                >
                  Close
                </button>
              </div>
            </div>
            <div className="max-h-[84vh] overflow-auto p-4">
              {viewMode === "readable" && renderReadable(content)}
              {viewMode === "visual" && renderVisual()}
              {viewMode === "json" && (
                <pre className="rounded-lg bg-ink p-3 text-xs text-mist whitespace-pre-wrap break-words">
                  {JSON.stringify(content, null, 2)}
                </pre>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}

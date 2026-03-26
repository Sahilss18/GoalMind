import OptionButton from "./OptionButton";

export default function SuggestionPopup({ open, input, question, options, onClose, onSelect, onRunAnyway }) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-ink/55 px-4">
      <div className="w-full max-w-xl rounded-2xl bg-white p-6 shadow-soft">
        <div className="mb-4 flex items-start justify-between gap-3">
          <div>
            <h3 className="font-heading text-2xl text-ink">Clarify Your Goal</h3>
            <p className="mt-1 text-sm text-ink/70">
              {question || "Your request looks broad. Pick a focused option to continue."}
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-md border border-ink/20 px-2 py-1 text-xs text-ink/70 hover:bg-mist"
          >
            Close
          </button>
        </div>

        <p className="rounded-lg border border-ink/10 bg-mist p-3 text-sm text-ink/80">Input: {input}</p>

        <div className="mt-4 space-y-2">
          {options.map((option) => (
            <OptionButton key={option} label={option} onClick={() => onSelect(option)} />
          ))}
        </div>

        <div className="mt-4 flex items-center justify-between gap-2 border-t border-ink/10 pt-4">
          <p className="text-xs text-ink/60">Need speed? You can run with your original prompt directly.</p>
          <button
            type="button"
            onClick={onRunAnyway}
            className="rounded-md bg-ocean px-3 py-1.5 text-xs font-medium text-white hover:bg-ocean/90"
          >
            Run Anyway
          </button>
        </div>
      </div>
    </div>
  );
}

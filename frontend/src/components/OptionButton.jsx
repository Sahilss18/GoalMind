export default function OptionButton({ label, onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="w-full rounded-xl border border-ocean/30 bg-white px-4 py-3 text-left text-sm font-medium text-ink transition hover:border-ocean hover:bg-mist"
    >
      {label}
    </button>
  );
}

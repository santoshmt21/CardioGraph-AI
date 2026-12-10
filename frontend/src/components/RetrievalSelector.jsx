export default function RetrievalSelector({ mode, onChange, disabled }) {
  return (
    <label className="flex items-center gap-2 text-sm text-gray-600">
      Retrieval
      <select
        className="rounded-full border border-gray-300 bg-white px-4 py-2 text-xs font-semibold text-[#111318]"
        value={mode}
        disabled={disabled}
        onChange={(event) => onChange(event.target.value)}
      >
        {["auto", "vector", "graph", "hybrid"].map((item) => (
          <option key={item} value={item}>
            {item.toUpperCase()}
          </option>
        ))}
      </select>
    </label>
  );
}

export default function StatsCard({ label, value, detail }) {
  return (
    <article className="rounded-3xl border border-gray-200 bg-[#F8F9FB] p-5 transition hover:-translate-y-0.5 hover:border-violet-200">
      <p className="text-sm text-gray-500">{label}</p>
      <p className="mt-2 text-3xl font-semibold text-[#111318]">{value ?? "—"}</p>
      {detail && <p className="mt-1 text-xs text-gray-400">{detail}</p>}
    </article>
  );
}

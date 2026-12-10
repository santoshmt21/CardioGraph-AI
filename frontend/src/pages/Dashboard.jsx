import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import LoadingIndicator from "../components/LoadingIndicator";
import StatsCard from "../components/StatsCard";
import { getErrorMessage, getStats } from "../services/api";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    getStats()
      .then((result) => {
        if (active) setStats(result);
      })
      .catch((requestError) => {
        if (active) setError(getErrorMessage(requestError));
      });

    return () => {
      active = false;
    };
  }, []);

  const nodeTypes = Object.entries(stats?.graph?.node_types || {}).map(
    ([name, count]) => ({ name, count }),
  );

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[11px] font-semibold uppercase tracking-[0.2em] text-[#635BFF]">
            Workspace telemetry
          </p>
          <h1 className="mt-1 text-3xl font-medium tracking-tight sm:text-5xl">
            Research dashboard
          </h1>
          <p className="mt-2 text-sm text-gray-500">
            Voice-enabled GraphRAG for cardiometabolic medicine.
          </p>
        </div>
        <Link
          to="/chat"
          className="rounded-full bg-[#111318] px-5 py-2.5 text-xs font-semibold uppercase tracking-wider text-white transition hover:bg-[#635BFF]"
        >
          Ask AI assistant
        </Link>
      </header>

      {error ? (
        <p className="rounded-xl border border-red-200 bg-red-50 p-4 text-red-700" role="alert">
          {error}
        </p>
      ) : !stats ? (
        <LoadingIndicator text="Loading knowledge-base statistics…" />
      ) : (
        <>
          <section className="grid grid-cols-2 gap-3 xl:grid-cols-4">
            <StatsCard label="Medical documents" value={stats.documents} />
            <StatsCard label="Graph entities" value={stats.graph.total_nodes} />
            <StatsCard
              label="Relationships"
              value={stats.graph.total_edges}
              detail={`${stats.graph.retrievable_edges} retrievable`}
            />
            <StatsCard
              label="Vector chunks"
              value={stats.vector_chunks}
              detail={`${stats.embedding_dimension} dimensions`}
            />
          </section>

          <div className="grid gap-5 lg:grid-cols-[2fr_1fr]">
            <section className="glass-panel min-w-0 p-5 sm:p-7">
              <h2 className="font-semibold">Entity distribution</h2>
              <p className="mt-1 text-sm text-gray-500">
                Extracted graph nodes grouped by biomedical class.
              </p>
              <div className="mt-5 h-[280px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={nodeTypes}>
                    <XAxis dataKey="name" tick={{ fill: "#64748b", fontSize: 11 }} />
                    <YAxis tick={{ fill: "#64748b" }} />
                    <Tooltip
                      contentStyle={{
                        background: "#ffffff",
                        border: "1px solid #e2e8f0",
                        borderRadius: 12,
                      }}
                    />
                    <Bar dataKey="count" fill="#8b7cfa" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section className="glass-panel space-y-3 p-5 sm:p-7">
              <h2 className="font-semibold">Inference runtime</h2>
              <p className="text-sm text-gray-600">LLM: {stats.llm_model}</p>
              <p className="text-sm text-gray-600">Speech: {stats.asr_model}</p>
              <p className="text-sm text-gray-600">Embeddings: {stats.embedding_model}</p>
              <p className="border-t border-gray-200 pt-3 text-xs text-amber-700">
                {stats.medical_validation}
              </p>
              <p className="text-xs text-gray-500">Corpus: MedlinePlus · openFDA</p>
            </section>
          </div>
        </>
      )}
    </div>
  );
}

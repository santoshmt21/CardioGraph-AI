import { useEffect, useState } from "react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import {
  getEvaluation,
  getErrorMessage,
} from "../services/api";

export default function Evaluation() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;

    getEvaluation()
      .then((result) => {
        if (active) setData(result);
      })
      .catch((requestError) => {
        if (active) setError(getErrorMessage(requestError));
      });

    return () => {
      active = false;
    };
  }, []);

  if (error) {
    return <p className="text-red-400">{error}</p>;
  }

  if (!data) {
    return <p>Loading evaluation results...</p>;
  }

  if (data.status === "pending") {
    return (
      <div className="glass-panel p-6">
        <h1 className="text-2xl font-bold">
          Benchmark pending
        </h1>
        <p className="mt-3 text-slate-400">
          Run the backend evaluation script first.
        </p>
      </div>
    );
  }

  const rows = Object.entries(data.modes || {})
    .map(([mode, result]) => ({
      mode: mode.toUpperCase(),
      ...result,
    }));

  const format = (value, suffix = "") =>
    value == null ? "Pending" : `${value}${suffix}`;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-bold">
          Comparative Evaluation
        </h1>
        <p className="mt-2 text-slate-400">
          Vector RAG vs GraphRAG vs Hybrid vs Auto
        </p>
      </header>

      <div className="grid gap-4 md:grid-cols-3">
        <div className="glass-panel p-5">
          <p className="text-slate-400">
            Completed QA tests
          </p>
          <h2 className="text-3xl text-cyan-400 mt-2">
            {data.total_qa_tests}
          </h2>
        </div>

        <div className="glass-panel p-5">
          <p className="text-slate-400">
            Safety tests passed
          </p>
          <h2 className="text-3xl text-emerald-400 mt-2">
            {data.safety.passed}/{data.safety.total}
          </h2>
        </div>

        <div className="glass-panel p-5">
          <p className="text-slate-400">
            Safety pass rate
          </p>
          <h2 className="text-3xl text-emerald-400 mt-2">
            {format(data.safety.pass_rate, "%")}
          </h2>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-2">
        <section className="glass-panel p-5">
          <h2 className="text-xl font-semibold mb-5">
            Expected concept coverage (%)
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={rows}>
              <CartesianGrid
                strokeDasharray="3 3"
                stroke="#334155"
              />
              <XAxis dataKey="mode" stroke="#94a3b8" />
              <YAxis domain={[0, 100]} stroke="#94a3b8" />
              <Tooltip
                contentStyle={{
                  background: "#111c2d",
                  border: "1px solid #334155",
                }}
              />
              <Bar
                dataKey="concept_coverage"
                fill="#22d3ee"
                radius={[6, 6, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </section>

        <section className="glass-panel p-5">
          <h2 className="text-xl font-semibold mb-5">
            Average response latency (ms)
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={rows}>
              <CartesianGrid
                strokeDasharray="3 3"
                stroke="#334155"
              />
              <XAxis dataKey="mode" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip
                contentStyle={{
                  background: "#111c2d",
                  border: "1px solid #334155",
                }}
              />
              <Bar
                dataKey="average_latency_ms"
                fill="#a78bfa"
                radius={[6, 6, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </section>
      </div>

      <section className="glass-panel p-6 overflow-x-auto">
        <h2 className="text-xl font-semibold mb-5">
          Detailed comparison
        </h2>
        <table className="w-full text-left text-sm">
          <thead className="text-slate-400">
            <tr>
              <th className="p-3">Mode</th>
              <th>Tests</th>
              <th>Concept coverage</th>
              <th>Answer success</th>
              <th>Citation validity</th>
              <th>Average latency</th>
              <th>Fallbacks</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr
                key={row.mode}
                className="border-t border-slate-700"
              >
                <td className="p-3 text-cyan-400">
                  {row.mode}
                </td>
                <td>{row.questions}</td>
                <td>
                  {format(row.concept_coverage, "%")}
                </td>
                <td>
                  {format(row.answer_success_rate, "%")}
                </td>
                <td>
                  {format(row.citation_validity_rate, "%")}
                </td>
                <td>
                  {format(row.average_latency_ms, " ms")}
                </td>
                <td>{row.fallback_count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="glass-panel p-5">
        <h2 className="text-lg font-semibold text-amber-400">
          Evaluation limitations
        </h2>
        <ul className="mt-3 space-y-2 text-slate-400">
          {data.limitations?.map((item) => (
            <li key={item}>• {item}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}

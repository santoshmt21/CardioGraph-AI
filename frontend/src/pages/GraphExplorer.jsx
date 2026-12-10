import { useEffect, useState } from "react";

import KnowledgeGraph from "../components/KnowledgeGraph";
import LoadingIndicator from "../components/LoadingIndicator";
import { getErrorMessage, getGraph, searchEntities } from "../services/api";

export default function GraphExplorer() {
  const [data, setData] = useState(null);
  const [entities, setEntities] = useState([]);
  const [entity, setEntity] = useState("");
  const [query, setQuery] = useState("");
  const [curatedOnly, setCuratedOnly] = useState(true);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");

    getGraph({ curatedOnly, entity: entity || null })
      .then((result) => {
        if (active) setData(result);
      })
      .catch((requestError) => {
        if (!active) return;
        setData(null);
        setError(getErrorMessage(requestError));
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [curatedOnly, entity]);

  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      searchEntities(query, null, 100)
        .then((result) => {
          if (active) setEntities(result.entities);
        })
        .catch(() => {
          if (active) setEntities([]);
        });
    }, 250);

    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [query]);

  return (
    <div className="space-y-5">
      <header>
        <p className="text-[11px] font-semibold uppercase tracking-[0.2em] text-[#635BFF]">
          Biomedical knowledge network
        </p>
        <h1 className="mt-1 text-3xl font-medium tracking-tight sm:text-4xl">Graph explorer</h1>
      </header>

      <div className="flex flex-wrap items-center gap-3">
        <input
          className="min-w-52 rounded-full border border-gray-300 bg-white px-4 py-2.5 text-sm"
          placeholder="Search entities"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
        <select
          className="min-w-56 rounded-full border border-gray-300 bg-white px-4 py-2.5 text-sm"
          value={entity}
          onChange={(event) => setEntity(event.target.value)}
        >
          <option value="">All entities</option>
          {entity && !entities.some((item) => item.id === entity) && (
            <option value={entity}>{entity}</option>
          )}
          {entities.map((item) => (
            <option key={item.id} value={item.id}>
              {item.name}
            </option>
          ))}
        </select>
        <label className="flex items-center gap-2 rounded-full border border-gray-200 bg-[#F6F7F9] px-4 py-2.5 text-sm">
          <input
            type="checkbox"
            checked={curatedOnly}
            onChange={(event) => setCuratedOnly(event.target.checked)}
          />
          Source-curated only
        </label>
      </div>

      {!curatedOnly && (
        <p className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800">
          Research inspection only: unreviewed relationships may be incorrect.
        </p>
      )}
      {error && (
        <p className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700" role="alert">
          {error}
        </p>
      )}

      <section className="glass-panel p-4 sm:p-5">
        {loading ? (
          <LoadingIndicator text="Loading graph data…" />
        ) : (
          <>
            <p className="mb-3 text-sm text-gray-500">
              {data?.node_count ?? 0} nodes · {data?.edge_count ?? 0} edges
            </p>
            <KnowledgeGraph data={data} height={500} />
          </>
        )}
      </section>
    </div>
  );
}

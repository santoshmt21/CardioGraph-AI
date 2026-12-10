import { useEffect, useMemo, useRef, useState } from "react";
import ForceGraph2D from "react-force-graph-2d";

const CATEGORY_COLORS = {
  Disease: "#22d3ee",
  Drug: "#8b7cfa",
  Test: "#10b981",
  Symptom: "#f59e0b",
  RiskFactor: "#f97316",
  Complication: "#f43f5e",
};

function safeLabel(value) {
  return String(value || "").replace(/[<>&]/g, "");
}

export default function KnowledgeGraph({ data, height = 360 }) {
  const containerRef = useRef(null);
  const [width, setWidth] = useState(320);
  const [selected, setSelected] = useState(null);

  const graph = useMemo(
    () => ({
      nodes: (data?.nodes || []).map((node) => ({ ...node })),
      links: (data?.links || []).map((link) => ({ ...link })),
    }),
    [data],
  );

  useEffect(() => {
    const observer = new ResizeObserver(([entry]) => {
      setWidth(Math.max(1, entry.contentRect.width));
    });

    if (containerRef.current) observer.observe(containerRef.current);
    return () => observer.disconnect();
  }, []);

  useEffect(() => setSelected(null), [data]);

  return (
    <div>
      <div
        ref={containerRef}
        className="overflow-hidden rounded-xl border border-gray-200 bg-white"
      >
        {graph.nodes.length > 0 ? (
          <ForceGraph2D
            graphData={graph}
            width={width}
            height={height}
            backgroundColor="#ffffff"
            nodeColor={(node) => CATEGORY_COLORS[node.type] || "#94a3b8"}
            nodeLabel={(node) => safeLabel(node.name || node.id)}
            linkColor={() => "#cbd5e1"}
            linkDirectionalArrowLength={4}
            linkDirectionalArrowRelPos={1}
            linkLabel={(link) => safeLabel(link.relationship)}
            onNodeClick={(node) => setSelected({ name: node.name, type: node.type })}
            onLinkClick={(link) => setSelected(link)}
            nodeCanvasObjectMode={() => "after"}
            nodeCanvasObject={(node, context, scale) => {
              context.font = `${12 / scale}px Arial`;
              context.fillStyle = "#334155";
              context.textAlign = "center";
              context.fillText(node.name || node.id, node.x, node.y + 9 / scale + 5);
            }}
          />
        ) : (
          <div className="p-8 text-center text-sm text-gray-500">
            No graph relationships available.
          </div>
        )}
      </div>

      <div className="mt-3 flex flex-wrap gap-3 text-xs">
        {Object.entries(CATEGORY_COLORS).map(([category, color]) => (
          <span key={category} style={{ color }}>
            ● {category}
          </span>
        ))}
      </div>

      {selected && (
        <div className="mt-3 break-words rounded-lg border border-gray-200 bg-white p-3 text-sm">
          <strong>{selected.name || selected.relationship}</strong>
          <p>{selected.type || selected.review_status}</p>
          <p>{selected.evidence}</p>
          {selected.source_url?.startsWith("https://") && (
            <a
              className="text-indigo-600 underline"
              href={selected.source_url}
              target="_blank"
              rel="noreferrer"
            >
              View evidence source
            </a>
          )}
        </div>
      )}
    </div>
  );
}

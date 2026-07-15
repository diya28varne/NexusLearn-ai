"use client";

import type { KnowledgeGraph } from "@/types/library";

const STATUS_COLORS: Record<string, string> = {
  completed: "border-campus-success/50 bg-campus-success/10",
  available: "border-campus-accent/40 bg-campus-accent/10",
  revision_due: "border-campus-warn/50 bg-campus-warn/10",
  locked: "border-white/10 bg-campus-bg/40 opacity-60",
};

export function KnowledgeGraphView({ graph }: { graph: KnowledgeGraph }) {
  const positions: Record<string, { x: number; y: number }> = {};
  graph.nodes.forEach((node, index) => {
    const col = index % 3;
    const row = Math.floor(index / 3);
    positions[node.node_key] = { x: col * 220 + 20, y: row * 120 + 20 };
  });

  const width = 680;
  const height = Math.max(280, Math.ceil(graph.nodes.length / 3) * 120 + 80);

  return (
    <div className="overflow-x-auto rounded-xl border border-white/10 bg-campus-card p-4">
      <svg width={width} height={height} className="min-w-full">
        {graph.edges.map((edge) => {
          const from = positions[edge.source];
          const to = positions[edge.target];
          if (!from || !to) return null;
          return (
            <line
              key={`${edge.source}-${edge.target}`}
              x1={from.x + 90}
              y1={from.y + 30}
              x2={to.x + 90}
              y2={to.y + 30}
              stroke="rgba(56,189,248,0.35)"
              strokeWidth={2}
              markerEnd="url(#arrow)"
            />
          );
        })}
        <defs>
          <marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
            <path d="M0,0 L6,3 L0,6 Z" fill="rgba(56,189,248,0.6)" />
          </marker>
        </defs>
        {graph.nodes.map((node) => {
          const pos = positions[node.node_key];
          return (
            <foreignObject
              key={node.node_key}
              x={pos.x}
              y={pos.y}
              width={180}
              height={70}
            >
              <div
                className={`rounded-lg border px-3 py-2 text-xs ${
                  STATUS_COLORS[node.status] ?? STATUS_COLORS.available
                }`}
              >
                <p className="font-medium text-white">{node.title}</p>
                <p className="mt-1 capitalize text-slate-400">
                  {node.status.replace("_", " ")} · {Math.round(node.mastery * 100)}%
                </p>
              </div>
            </foreignObject>
          );
        })}
      </svg>
    </div>
  );
}

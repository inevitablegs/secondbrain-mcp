/**
 * Graph visualization panel — renders entity-relation graph using vis-network.
 */

import { useEffect, useRef, useCallback } from "react";
import { toRenderGraph } from "../../lib/graph/renderer";
import { ENTITY_COLORS } from "../../config/constants";
import type { GraphEntity, GraphRelation } from "../../types/graph";

export interface GraphPanelProps {
  entities: GraphEntity[];
  relations: GraphRelation[];
  onSelectEntity?: (id: string) => void;
}

export default function GraphPanel({
  entities,
  relations,
  onSelectEntity,
}: GraphPanelProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const networkRef = useRef<unknown>(null);

  const renderGraph = useCallback(() => {
    const el = containerRef.current;
    if (!el || entities.length === 0) return;

    const { nodes, edges } = toRenderGraph(entities, relations);

    // Use vis-network from window (loaded via CDN or lib/)
    const vis = (window as unknown as Record<string, unknown>).vis as
      | { Network: new (...args: unknown[]) => unknown; DataSet: new (data: unknown[]) => unknown }
      | undefined;
    if (!vis) return;

    const dataNodes = new vis.DataSet(
      nodes.map((n) => ({
        id: n.id,
        label: n.label,
        color: ENTITY_COLORS[n.type] ?? ENTITY_COLORS.default,
        shape: "dot",
        size: 14,
      })),
    );

    const dataEdges = new vis.DataSet(
      edges.map((e) => ({
        from: e.from,
        to: e.to,
        label: e.label,
        arrows: "to",
        font: { size: 10, color: "#6b7280" },
      })),
    );

    const options = {
      nodes: { font: { color: "#e5e7eb", size: 12 } },
      edges: { color: { color: "#4b5563", highlight: "#8b5cf6" } },
      physics: { stabilization: { iterations: 80 } },
      interaction: { hover: true },
    };

    const network = new vis.Network(el, { nodes: dataNodes, edges: dataEdges }, options);
    networkRef.current = network;

    if (onSelectEntity) {
      (network as Record<string, (...args: unknown[]) => void>).on(
        "selectNode",
        (params: { nodes: string[] }) => {
          if (params.nodes[0]) onSelectEntity(params.nodes[0]);
        },
      );
    }
  }, [entities, relations, onSelectEntity]);

  useEffect(() => {
    renderGraph();
    return () => {
      if (networkRef.current) {
        (networkRef.current as Record<string, () => void>).destroy();
        networkRef.current = null;
      }
    };
  }, [renderGraph]);

  return (
    <div
      ref={containerRef}
      className="h-full min-h-[400px] w-full rounded-lg border border-gray-800 bg-gray-950"
    />
  );
}

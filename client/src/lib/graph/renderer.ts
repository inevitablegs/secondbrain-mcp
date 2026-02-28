/**
 * Graph renderer — thin abstraction over a force-directed canvas rendering.
 * For MVP this is a data-preparation layer; full vis.js / d3 wiring later.
 */

import type { GraphEntity, GraphRelation } from "../../types/graph";
import { ENTITY_COLORS } from "../../config/constants";

export interface GraphNode {
  id: string;
  label: string;
  type: string;
  color: string;
}

export interface GraphEdge {
  from: string;
  to: string;
  label: string;
  weight: number;
}

/** Convert raw API entities + relations → renderable nodes/edges */
export function toRenderGraph(
  entities: GraphEntity[],
  relations: GraphRelation[],
): { nodes: GraphNode[]; edges: GraphEdge[] } {
  const nodes: GraphNode[] = entities.map((e) => ({
    id: e.key,
    label: e.name || e.key,
    type: e.type,
    color: ENTITY_COLORS[e.type.toLowerCase()] ?? ENTITY_COLORS.default,
  }));

  const edges: GraphEdge[] = relations.map((r) => ({
    from: r.source,
    to: r.target,
    label: r.relation,
    weight: r.weight ?? 1,
  }));

  return { nodes, edges };
}

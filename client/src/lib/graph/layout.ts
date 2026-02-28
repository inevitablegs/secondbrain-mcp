/**
 * Graph layout utilities — position nodes in 2D space.
 * Placeholder: uses a simple radial layout.  Replace with d3-force or
 * vis.js for production.
 */

import type { GraphNode } from "./renderer";

export interface PositionedNode extends GraphNode {
  x: number;
  y: number;
}

/** Arrange nodes in a circle */
export function radialLayout(
  nodes: GraphNode[],
  cx = 400,
  cy = 300,
  radius = 250,
): PositionedNode[] {
  return nodes.map((n, i) => {
    const angle = (2 * Math.PI * i) / nodes.length;
    return {
      ...n,
      x: cx + radius * Math.cos(angle),
      y: cy + radius * Math.sin(angle),
    };
  });
}

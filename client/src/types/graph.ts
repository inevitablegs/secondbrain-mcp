// ─── Graph Types ──────────────────────────────────────────────────

export interface GraphEntity {
  key: string;
  name: string;
  type: string;
  description?: string;
  mention_count?: number;
}

export interface GraphRelation {
  source: string;
  target: string;
  relation: string;
  weight?: number;
}

export interface GraphQueryRequest {
  query: string;
  mode: "entities" | "relations" | "neighbors";
  top_k?: number;
}

export interface GraphQueryResponse {
  entities?: GraphEntity[];
  relations?: GraphRelation[];
  neighbors?: string[];
  stats?: { nodes: number; edges: number };
}

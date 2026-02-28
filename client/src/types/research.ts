// ─── Research Types ───────────────────────────────────────────────

export interface ResearchRequest {
  query: string;
  depth: "quick" | "standard" | "deep";
}

export interface ResearchSource {
  title: string;
  url: string;
  source: string;
  snippet?: string;
}

export interface ResearchResponse {
  report: string;
  sources: ResearchSource[];
  sources_count: number;
  processing_time_ms: number;
}

// ─── Search / Chat Types ─────────────────────────────────────────

export interface SearchRequest {
  query: string;
  top_k?: number;
  mode?: "hybrid" | "vector" | "graph" | "lexical";
  document_ids?: string[];
}

export interface SearchResult {
  chunk_id: string;
  content: string;
  similarity: number;
  document_id: string;
  document_title: string;
  metadata: Record<string, unknown>;
}

export interface SearchResponse {
  results: SearchResult[];
  answer?: string;
  query_type: string;
  total_chunks_searched: number;
  processing_time_ms: number;
}

// ─── Documents ────────────────────────────────────────────────────

export interface Document {
  document_id: string;
  title: string;
  source_type: "file" | "email" | "web" | "meeting" | "note";
  content_hash: string;
  chunk_count: number;
  entity_count: number;
  created_at: string;
  updated_at: string;
  metadata: Record<string, unknown>;
}

export interface IngestResult {
  document_id: string;
  title: string;
  chunks: number;
  entities: number;
  relations: number;
  processing_time_ms: number;
}

// ─── Memory ───────────────────────────────────────────────────────

export interface Memory {
  memory_id: string;
  content: string;
  tags: string[];
  created_at: string;
  similarity?: number;
}

// ─── Health ───────────────────────────────────────────────────────

export interface HealthResponse {
  status: string;
  version: string;
  inference_provider: string;
  uptime_seconds: number;
}

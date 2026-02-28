// ─── Shared API contract types (server ↔ client) ────────────────

export interface ApiError {
  detail: string;
  status_code: number;
}

export interface HealthResponse {
  status: "ok" | "degraded" | "error";
  version: string;
  inference_provider: string;
  vector_store: string;
  uptime_seconds: number;
}

export interface IngestResponse {
  document_id: string;
  title: string;
  chunks: number;
  entities: number;
  relations: number;
  processing_time_ms: number;
}

export interface SearchRequest {
  query: string;
  top_k?: number;
  mode?: "hybrid" | "vector" | "graph" | "lexical";
  document_ids?: string[];
}

export interface SearchResultItem {
  chunk_id: string;
  content: string;
  similarity: number;
  document_id: string;
  document_title: string;
  metadata: Record<string, unknown>;
}

export interface SearchResponse {
  results: SearchResultItem[];
  answer?: string;
  query_type: string;
  total_chunks_searched: number;
  processing_time_ms: number;
}

export interface TaskItem {
  task_id: string;
  title: string;
  description?: string;
  status: "pending" | "in_progress" | "done" | "cancelled";
  priority: "critical" | "high" | "medium" | "low";
  assignee?: string;
  due_date?: string;
  source_document_id?: string;
  created_at: string;
}

export interface MemoryItem {
  memory_id: string;
  content: string;
  tags: string[];
  created_at: string;
  similarity?: number;
}

// ─── MCP Protocol Types ──────────────────────────────────────────

export interface MCPTool {
  name: string;
  description: string;
  inputSchema: {
    type: "object";
    properties: Record<string, MCPParameter>;
    required?: string[];
  };
}

export interface MCPParameter {
  type: string;
  description?: string;
  enum?: string[];
  default?: unknown;
}

export interface MCPToolCall {
  name: string;
  arguments: Record<string, unknown>;
}

export interface MCPToolResult {
  content: MCPContent[];
  isError?: boolean;
}

export interface MCPContent {
  type: "text" | "image" | "resource";
  text?: string;
  data?: string;
  mimeType?: string;
}

export interface MCPServerInfo {
  name: string;
  version: string;
  tools: MCPTool[];
}

// ─── MCP Tool Names (mirrors server) ────────────────────────────

export const MCP_TOOLS = {
  INGEST_DOCUMENT: "ingest_document",
  INGEST_EMAIL: "ingest_email",
  INGEST_MEETING: "ingest_meeting",
  INGEST_WEB: "ingest_web",
  SEARCH_KNOWLEDGE: "search_knowledge",
  EXTRACT_TASKS: "extract_tasks",
  DAILY_BRIEF: "daily_brief",
  RESEARCH_REPORT: "research_report",
  MEMORY_STORE: "memory_store",
  GRAPH_QUERY: "graph_query",
} as const;

export type MCPToolName = (typeof MCP_TOOLS)[keyof typeof MCP_TOOLS];

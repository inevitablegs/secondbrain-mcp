/**
 * Typed MCP tool helpers — thin wrappers around mcpClient.callTool().
 */

import { mcpClient } from "./client";
import { MCP_TOOLS } from "../../types/mcp";
import type { SearchResponse, ResearchResponse, IngestResult } from "../../types/research";
import type { GraphQueryResponse } from "../../types/graph";
import type { Task } from "../../types/task";

export async function searchKnowledge(
  query: string,
  topK = 10,
): Promise<SearchResponse> {
  const res = await mcpClient.callTool({
    name: MCP_TOOLS.SEARCH_KNOWLEDGE,
    arguments: { query, top_k: topK },
  });
  if (res.isError) throw new Error(res.content[0]?.text ?? "search failed");
  return JSON.parse(res.content[0]?.text ?? "{}");
}

export async function ingestDocument(
  url: string,
): Promise<IngestResult> {
  const res = await mcpClient.callTool({
    name: MCP_TOOLS.INGEST_WEB,
    arguments: { url },
  });
  if (res.isError) throw new Error(res.content[0]?.text ?? "ingest failed");
  return JSON.parse(res.content[0]?.text ?? "{}");
}

export async function researchReport(
  query: string,
  depth: "quick" | "standard" | "deep" = "standard",
): Promise<ResearchResponse> {
  const res = await mcpClient.callTool({
    name: MCP_TOOLS.RESEARCH_REPORT,
    arguments: { query, depth },
  });
  if (res.isError) throw new Error(res.content[0]?.text ?? "research failed");
  return JSON.parse(res.content[0]?.text ?? "{}");
}

export async function graphQuery(
  query: string,
  mode: "entities" | "relations" | "neighbors",
  topK = 20,
): Promise<GraphQueryResponse> {
  const res = await mcpClient.callTool({
    name: MCP_TOOLS.GRAPH_QUERY,
    arguments: { query, mode, top_k: topK },
  });
  if (res.isError) throw new Error(res.content[0]?.text ?? "graph query failed");
  return JSON.parse(res.content[0]?.text ?? "{}");
}

export async function extractTasks(): Promise<{ tasks: Task[] }> {
  const res = await mcpClient.callTool({
    name: MCP_TOOLS.EXTRACT_TASKS,
    arguments: {},
  });
  if (res.isError) throw new Error(res.content[0]?.text ?? "extract tasks failed");
  return JSON.parse(res.content[0]?.text ?? "{}");
}

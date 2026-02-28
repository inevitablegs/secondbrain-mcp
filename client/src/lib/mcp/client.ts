/**
 * MCP client — wraps fetch calls to the MCP REST bridge.
 */

import { API_CONFIG } from "../../config/api";
import type { MCPToolCall, MCPToolResult, MCPServerInfo } from "../../types/mcp";

export class McpClient {
  private serverUrl: string;

  constructor(serverUrl = API_CONFIG.DEFAULT_SERVER_URL) {
    this.serverUrl = serverUrl;
  }

  setServerUrl(url: string) {
    this.serverUrl = url;
  }

  /** List available MCP tools */
  async listTools(): Promise<MCPServerInfo> {
    const resp = await fetch(`${this.serverUrl}/api/v1/mcp/tools`, {
      signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
    });
    if (!resp.ok) throw new Error(`MCP list_tools failed: ${resp.status}`);
    return resp.json();
  }

  /** Call a single MCP tool */
  async callTool(call: MCPToolCall): Promise<MCPToolResult> {
    const resp = await fetch(`${this.serverUrl}/api/v1/mcp/call`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(call),
      signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
    });
    if (!resp.ok) throw new Error(`MCP call failed: ${resp.status}`);
    return resp.json();
  }
}

/** Singleton MCP client */
export const mcpClient = new McpClient();

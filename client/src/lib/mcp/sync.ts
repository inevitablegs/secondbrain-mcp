/**
 * MCP sync utilities — keeps the MCP client in sync with user-preferred server URL
 * and manages connection state.
 */

import { mcpClient } from "./client";

let currentUrl = "";

/**
 * Ensure the MCP client points at the correct server.
 * Call this whenever serverUrl changes (e.g. from the store).
 */
export function syncMcpServer(serverUrl: string): void {
  if (serverUrl !== currentUrl) {
    currentUrl = serverUrl;
    mcpClient.setServerUrl(serverUrl);
  }
}

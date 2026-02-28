/**
 * API configuration — endpoints, timeouts, limits.
 */
export const API_CONFIG = {
  /** Default server URL */
  DEFAULT_SERVER_URL: "http://localhost:8000",

  /** MCP Streamable HTTP endpoint */
  MCP_ENDPOINT: "http://localhost:8765/mcp",

  /** Health check interval in ms */
  HEALTH_CHECK_INTERVAL: 30_000,

  /** API request timeout in ms */
  API_TIMEOUT: 30_000,

  /** Upload timeout in ms */
  UPLOAD_TIMEOUT: 120_000,

  /** Max search results to display */
  MAX_SEARCH_RESULTS: 20,

  /** Max file upload size in bytes (50 MB) */
  MAX_UPLOAD_SIZE: 50 * 1024 * 1024,

  /** Supported file extensions for ingestion */
  SUPPORTED_FILE_TYPES: [
    ".pdf",
    ".docx",
    ".doc",
    ".txt",
    ".md",
    ".html",
    ".htm",
    ".csv",
    ".json",
  ] as const,
} as const;

/**
 * Environment-specific configuration.
 * Values that change between dev / staging / production.
 */
export const ENV = {
  /** True when running in development mode */
  isDev: import.meta.env.DEV,

  /** True when running inside the Tauri desktop shell */
  isTauri: "__TAURI_INTERNALS__" in window,

  /** Current mode (development | production) */
  mode: import.meta.env.MODE as "development" | "production",
} as const;

/**
 * Application-wide constants — branding, UI tokens, entity colours.
 */
export const APP_NAME = "SecondBrain";
export const APP_VERSION = "1.0.0";

/** IndexedDB database name */
export const CACHE_DB_NAME = "secondbrain-cache";

/** Default cache TTL in ms (1 hour) */
export const CACHE_TTL = 3_600_000;

/** Color palette for entity types in graph view */
export const ENTITY_COLORS: Record<string, string> = {
  person: "#60a5fa",
  organization: "#f59e0b",
  location: "#34d399",
  date: "#a78bfa",
  technology: "#f472b6",
  event: "#fb923c",
  default: "#9ca3af",
};

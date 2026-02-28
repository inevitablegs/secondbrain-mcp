/**
 * Graph store — manages knowledge-graph query state.
 * Gets serverUrl from useAppStore internally.
 */

import { create } from "zustand";
import { API_CONFIG } from "../config/api";
import { useAppStore } from "./appStore";
import type { GraphQueryResponse } from "../types/graph";

function getServerUrl(): string {
  return useAppStore.getState().serverUrl;
}

interface GraphState {
  query: string;
  mode: "local" | "global";
  results: GraphQueryResponse | null;
  loading: boolean;
  error: string | null;

  setQuery: (q: string) => void;
  setMode: (m: GraphState["mode"]) => void;
  runQuery: () => Promise<void>;
}

export const useGraphStore = create<GraphState>((set, get) => ({
  query: "",
  mode: "local",
  results: null,
  loading: false,
  error: null,

  setQuery: (q) => set({ query: q }),
  setMode: (m) => set({ mode: m }),

  runQuery: async () => {
    const { query, mode } = get();
    if (!query.trim()) return;
    set({ loading: true, error: null });
    try {
      const resp = await fetch(`${getServerUrl()}/api/v1/graph/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: query.trim(),
          mode,
          top_k: API_CONFIG.MAX_SEARCH_RESULTS,
        }),
        signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
      });
      if (!resp.ok) throw new Error(`${resp.status}`);
      const data: GraphQueryResponse = await resp.json();
      set({ results: data, loading: false });
    } catch (err) {
      set({
        error: err instanceof Error ? err.message : "Query failed",
        results: null,
        loading: false,
      });
    }
  },
}));

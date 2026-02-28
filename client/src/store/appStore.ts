/**
 * Root application store — connection state, server URL, health.
 * Domain-specific state lives in chatStore / graphStore / taskStore.
 */

import { create } from "zustand";
import { API_CONFIG } from "../config/api";
import type { HealthResponse } from "../types/research";

interface AppState {
  serverUrl: string;
  isConnected: boolean;
  inferenceProvider: string;

  setServerUrl: (url: string) => void;
  setInferenceProvider: (provider: string) => void;
  checkHealth: () => Promise<void>;
}

export const useAppStore = create<AppState>((set, get) => ({
  serverUrl: API_CONFIG.DEFAULT_SERVER_URL,
  isConnected: false,
  inferenceProvider: "unknown",

  setServerUrl: (url) => set({ serverUrl: url }),
  setInferenceProvider: (provider) => set({ inferenceProvider: provider }),

  checkHealth: async () => {
    try {
      const resp = await fetch(`${get().serverUrl}/health`, {
        signal: AbortSignal.timeout(5_000),
      });
      if (!resp.ok) throw new Error(`${resp.status}`);
      const data: HealthResponse = await resp.json();
      set({
        isConnected: true,
        inferenceProvider: data.inference_provider ?? "unknown",
      });
    } catch {
      set({ isConnected: false });
    }
  },
}));

/**
 * Chat / Search store — manages the conversation & RAG search state.
 * Gets serverUrl from useAppStore internally.
 */

import { create } from "zustand";
import { API_CONFIG } from "../config/api";
import { useAppStore } from "./appStore";
import type {
  SearchResult,
  SearchResponse,
  Memory,
} from "../types/research";

function getServerUrl(): string {
  return useAppStore.getState().serverUrl;
}

interface ChatState {
  // Search / chat
  searchResults: SearchResult[];
  searchLoading: boolean;
  searchError: string | null;

  // Memory
  memories: Memory[];
  memoriesLoading: boolean;

  // Actions
  search: (query: string, topK?: number) => Promise<void>;
  loadMemories: () => Promise<void>;
  storeMemory: (content: string, tags?: string[]) => Promise<void>;
  deleteMemory: (memoryId: string) => Promise<void>;
  recallMemories: (query: string) => Promise<void>;
}

export const useChatStore = create<ChatState>((set) => ({
  searchResults: [],
  searchLoading: false,
  searchError: null,
  memories: [],
  memoriesLoading: false,

  search: async (query, topK = API_CONFIG.MAX_SEARCH_RESULTS) => {
    set({ searchLoading: true, searchError: null });
    try {
      const resp = await fetch(`${getServerUrl()}/api/v1/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, top_k: topK }),
        signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
      });
      if (!resp.ok) throw new Error(`${resp.status}`);
      const data: SearchResponse = await resp.json();
      set({
        searchResults: data.results ?? [],
        searchLoading: false,
      });
    } catch (err) {
      set({
        searchResults: [],
        searchLoading: false,
        searchError: err instanceof Error ? err.message : "Search failed",
      });
    }
  },

  loadMemories: async () => {
    set({ memoriesLoading: true });
    try {
      const resp = await fetch(`${getServerUrl()}/api/v1/memory`, {
        signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
      });
      if (!resp.ok) throw new Error(`${resp.status}`);
      const data = await resp.json();
      set({ memories: data.memories ?? [], memoriesLoading: false });
    } catch {
      set({ memories: [], memoriesLoading: false });
    }
  },

  storeMemory: async (content, tags = []) => {
    await fetch(`${getServerUrl()}/api/v1/memory`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content, tags }),
      signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
    });
  },

  deleteMemory: async (memoryId) => {
    await fetch(`${getServerUrl()}/api/v1/memory/${memoryId}/delete`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: "{}",
      signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
    });
    // Reload memories
    useChatStore.getState().loadMemories();
  },

  recallMemories: async (query) => {
    try {
      const resp = await fetch(`${getServerUrl()}/api/v1/memory/recall`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, top_k: 10 }),
        signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
      });
      if (!resp.ok) throw new Error(`${resp.status}`);
      const data = await resp.json();
      set({ memories: data.memories ?? [] });
    } catch {
      // keep existing
    }
  },
}));

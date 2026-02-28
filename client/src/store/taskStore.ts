/**
 * Task store — manages task list state.
 * Gets serverUrl from useAppStore internally.
 */

import { create } from "zustand";
import { API_CONFIG } from "../config/api";
import { useAppStore } from "./appStore";
import type { Task, TaskUpdateRequest } from "../types/task";

function getServerUrl(): string {
  return useAppStore.getState().serverUrl;
}

interface TaskState {
  tasks: Task[];
  loading: boolean;
  error: string | null;

  loadTasks: () => Promise<void>;
  updateTask: (taskId: string, update: TaskUpdateRequest) => Promise<void>;
}

export const useTaskStore = create<TaskState>((set) => ({
  tasks: [],
  loading: false,
  error: null,

  loadTasks: async () => {
    set({ loading: true, error: null });
    try {
      const resp = await fetch(`${getServerUrl()}/api/v1/tasks`, {
        signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
      });
      if (!resp.ok) throw new Error(`${resp.status}`);
      const data = await resp.json();
      set({ tasks: data.tasks ?? [], loading: false });
    } catch (err) {
      set({
        tasks: [],
        loading: false,
        error: err instanceof Error ? err.message : "Failed to load tasks",
      });
    }
  },

  updateTask: async (taskId, update) => {
    try {
      await fetch(`${getServerUrl()}/api/v1/tasks/${taskId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(update),
        signal: AbortSignal.timeout(API_CONFIG.API_TIMEOUT),
      });
      // Reload
      useTaskStore.getState().loadTasks();
    } catch (err) {
      set({ error: err instanceof Error ? err.message : "Update failed" });
    }
  },
}));

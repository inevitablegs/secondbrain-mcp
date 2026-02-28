/**
 * Offline queue — stores pending mutations to sync when back online.
 */

import { dbGet, dbSet, dbDelete } from "./indexeddb";

const QUEUE_PREFIX = "offline_queue::";

export interface OfflineEntry {
  id: string;
  endpoint: string;
  method: "POST" | "PUT" | "DELETE";
  body: unknown;
  createdAt: number;
}

export async function enqueue(entry: Omit<OfflineEntry, "id" | "createdAt">): Promise<string> {
  const id = `${QUEUE_PREFIX}${crypto.randomUUID()}`;
  const item: OfflineEntry = {
    ...entry,
    id,
    createdAt: Date.now(),
  };
  await dbSet(id, item);
  return id;
}

export async function dequeue(id: string): Promise<void> {
  await dbDelete(id);
}

export async function peekAll(): Promise<OfflineEntry[]> {
  // We iterate all keys beginning with the queue prefix.
  // For a small queue this is fine; scale later if needed.
  const { getDB } = await import("./indexeddb");
  const db = await getDB();
  const allKeys = await db.getAllKeys("cache");
  const entries: OfflineEntry[] = [];

  for (const key of allKeys) {
    if (typeof key === "string" && key.startsWith(QUEUE_PREFIX)) {
      const val = await dbGet<OfflineEntry>(key);
      if (val) entries.push(val);
    }
  }
  return entries.sort((a, b) => a.createdAt - b.createdAt);
}

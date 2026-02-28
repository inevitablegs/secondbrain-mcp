/**
 * Offline-sync web worker.
 * Periodically syncs pending offline items with the server.
 *
 * Messages IN  → { type: "SET_SERVER_URL" | "SYNC_NOW" | "SET_INTERVAL" | "STOP", payload?: any }
 * Messages OUT → { type: "SYNC_COMPLETE" | "SYNC_ERROR", payload?: any }
 */

const DEFAULT_INTERVAL = 5 * 60 * 1000;
let intervalId: ReturnType<typeof setInterval> | null = null;
let serverUrl = "http://localhost:8000";

function openDB(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open("secondbrain-cache", 1);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains("cache")) {
        db.createObjectStore("cache");
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function getPending(): Promise<{ key: string; value: unknown }[]> {
  const db = await openDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction("cache", "readonly");
    const store = tx.objectStore("cache");
    const out: { key: string; value: unknown }[] = [];
    const cursorReq = store.openCursor();
    cursorReq.onsuccess = () => {
      const cursor = cursorReq.result;
      if (cursor) {
        const val = cursor.value as Record<string, unknown> | undefined;
        if (val && typeof val === "object" && "pending" in val && val.pending) {
          out.push({ key: String(cursor.key), value: val });
        }
        cursor.continue();
      } else {
        resolve(out);
      }
    };
    cursorReq.onerror = () => reject(cursorReq.error);
  });
}

async function markSynced(key: string): Promise<void> {
  const db = await openDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction("cache", "readwrite");
    const store = tx.objectStore("cache");
    const getReq = store.get(key);
    getReq.onsuccess = () => {
      const item = getReq.result;
      if (item && typeof item === "object") {
        delete (item as Record<string, unknown>).pending;
        store.put(item, key);
      }
      resolve();
    };
    getReq.onerror = () => reject(getReq.error);
  });
}

async function syncPending() {
  try {
    const pending = await getPending();
    if (pending.length === 0) {
      self.postMessage({ type: "SYNC_COMPLETE", payload: { synced: 0 } });
      return;
    }

    let synced = 0;
    for (const item of pending) {
      try {
        const res = await fetch(`${serverUrl}/api/v1/memory`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ content: item.value, tags: ["offline-sync"] }),
        });
        if (res.ok) {
          await markSynced(item.key);
          synced++;
        }
      } catch {
        // retry next cycle
      }
    }
    self.postMessage({
      type: "SYNC_COMPLETE",
      payload: { synced, total: pending.length },
    });
  } catch (err: unknown) {
    const msg = err instanceof Error ? err.message : "Unknown error";
    self.postMessage({ type: "SYNC_ERROR", payload: msg });
  }
}

self.addEventListener("message", (e: MessageEvent) => {
  const { type, payload } = e.data ?? {};
  switch (type) {
    case "SET_SERVER_URL":
      serverUrl = payload || serverUrl;
      break;
    case "SYNC_NOW":
      syncPending();
      break;
    case "SET_INTERVAL": {
      const ms = typeof payload === "number" ? payload : DEFAULT_INTERVAL;
      if (intervalId) clearInterval(intervalId);
      intervalId = setInterval(syncPending, ms);
      break;
    }
    case "STOP":
      if (intervalId) clearInterval(intervalId);
      intervalId = null;
      break;
  }
});

intervalId = setInterval(syncPending, DEFAULT_INTERVAL);

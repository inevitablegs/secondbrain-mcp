/**
 * IndexedDB primitives — open DB, get/set/delete.
 */

import { openDB, type IDBPDatabase } from "idb";
import { CACHE_DB_NAME } from "../../config/constants";

const DB_VERSION = 1;
const STORE_NAME = "cache";

let dbPromise: Promise<IDBPDatabase> | null = null;

export function getDB(): Promise<IDBPDatabase> {
  if (!dbPromise) {
    dbPromise = openDB(CACHE_DB_NAME, DB_VERSION, {
      upgrade(db) {
        if (!db.objectStoreNames.contains(STORE_NAME)) {
          db.createObjectStore(STORE_NAME);
        }
      },
    });
  }
  return dbPromise;
}

export async function dbGet<T>(key: string): Promise<T | undefined> {
  const db = await getDB();
  const item = await db.get(STORE_NAME, key);
  return item as T | undefined;
}

export async function dbSet(key: string, value: unknown): Promise<void> {
  const db = await getDB();
  await db.put(STORE_NAME, value, key);
}

export async function dbDelete(key: string): Promise<void> {
  const db = await getDB();
  await db.delete(STORE_NAME, key);
}

export async function dbClear(): Promise<void> {
  const db = await getDB();
  await db.clear(STORE_NAME);
}

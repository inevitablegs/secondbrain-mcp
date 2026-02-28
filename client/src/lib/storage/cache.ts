/**
 * High-level cache with TTL on top of IndexedDB.
 */

import { dbGet, dbSet, dbDelete, dbClear } from "./indexeddb";
import { CACHE_TTL } from "../../config/constants";

interface CacheEntry<T = unknown> {
  data: T;
  cachedAt: number;
  expiresAt: number;
}

export async function cacheGet<T>(key: string): Promise<T | undefined> {
  const entry = await dbGet<CacheEntry<T>>(key);
  if (!entry) return undefined;

  if (entry.expiresAt && Date.now() > entry.expiresAt) {
    await dbDelete(key);
    return undefined;
  }
  return entry.data;
}

export async function cacheSet(
  key: string,
  data: unknown,
  ttlMs = CACHE_TTL,
): Promise<void> {
  const entry: CacheEntry = {
    data,
    cachedAt: Date.now(),
    expiresAt: Date.now() + ttlMs,
  };
  await dbSet(key, entry);
}

export { dbClear as cacheClear };

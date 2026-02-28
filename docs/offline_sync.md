# Offline Sync Architecture

SecondBrain is designed as an **offline-first** application. The client works fully without a server connection, syncing data when connectivity is restored.

## Client-Side Storage

### IndexedDB Cache
- All API responses are cached in IndexedDB via the `idb` library
- Cache keys are based on endpoint + query parameters
- Default TTL: 1 hour (configurable in `src/config/index.ts`)
- Stale-while-revalidate pattern: serve cached data immediately, refresh in background

### Zustand Store
- In-memory state for the current session
- Persisted to `localStorage` for non-sensitive preferences (server URL, theme)
- Hydrated on app launch

## Sync Flow

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  User Action     │────►│  Zustand Store    │────►│  API Call        │
│  (search, store) │     │  (immediate UI)   │     │  (background)    │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                           │
                                                    ┌──────▼──────┐
                                              Yes ◄─┤  Online?     ├─► No
                                                    └──────────────┘
                                                     │               │
                                              ┌──────▼──────┐  ┌────▼──────────┐
                                              │  Send to     │  │  Queue in     │
                                              │  Server      │  │  IndexedDB    │
                                              └──────┬──────┘  │  (pending=true)│
                                                     │          └────┬──────────┘
                                              ┌──────▼──────┐       │
                                              │  Cache       │       │
                                              │  Response    │       │
                                              └─────────────┘       │
                                                                     │
                                    ┌────────────────────────────────┘
                                    │  When online again...
                                    ▼
                              ┌─────────────────┐
                              │  Web Worker       │
                              │  (syncWorker.ts)  │
                              │  • Every 5 min    │
                              │  • On reconnect   │
                              │  • Manual trigger  │
                              └─────────────────┘
```

## Web Worker (`syncWorker.ts`)

The sync worker runs in a separate thread and handles:

1. **Auto-sync** every 5 minutes (configurable)
2. **Pending item detection** — scans IndexedDB for items with `pending: true`
3. **Server upload** — POSTs pending items to the server
4. **Mark synced** — removes `pending` flag after successful upload

### Worker Messages

| Direction | Message | Payload | Description |
|-----------|---------|---------|-------------|
| Main → Worker | `SET_SERVER_URL` | string | Configure server endpoint |
| Main → Worker | `SYNC_NOW` | — | Trigger immediate sync |
| Main → Worker | `SET_INTERVAL` | number (ms) | Change auto-sync interval |
| Main → Worker | `STOP` | — | Stop auto-sync |
| Worker → Main | `SYNC_COMPLETE` | `{synced, total}` | Sync finished |
| Worker → Main | `SYNC_ERROR` | string | Sync failed |

## Conflict Resolution

For the current single-user design, conflicts are resolved with **last-write-wins**:

1. Local changes are tagged with timestamps
2. Server changes from ingestion are authoritative
3. Memory stores are append-only (no conflicts)
4. Task status updates use the latest timestamp

## Cache Invalidation

- **Search results**: Cached per query string, invalidated on new document ingestion
- **Task list**: Refetched on page load, cached for quick navigation
- **Memory list**: Server-authoritative, local cache for display
- **Graph data**: Cached per query, cleared on document changes

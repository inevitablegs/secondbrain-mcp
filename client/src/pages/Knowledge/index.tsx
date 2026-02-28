/**
 * Knowledge Graph page — query and visualize the entity-relation graph.
 */

import { useCallback } from "react";
import { Search } from "lucide-react";
import { useGraphStore, useAppStore } from "../../store";
import { GraphPanel, EntityCard } from "../../components/graph";
import { Spinner } from "../../components/ui";
import { ErrorBanner, EmptyState } from "../../components/ui/feedback";

export default function KnowledgePage() {
  const { isConnected } = useAppStore();
  const {
    query,
    mode,
    results,
    loading,
    error,
    setQuery,
    setMode,
    runQuery,
  } = useGraphStore();

  const handleSubmit = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault();
      if (query.trim()) runQuery();
    },
    [query, runQuery],
  );

  const entities = results?.entities ?? [];
  const relations = results?.relations ?? [];

  return (
    <div className="mx-auto flex h-full max-w-6xl flex-col animate-fade-in">
      <header className="mb-4">
        <h1 className="text-2xl font-bold text-white">Knowledge Graph</h1>
        <p className="mt-1 text-sm text-gray-400">
          Explore entities and their relationships
        </p>
      </header>

      {/* Search bar */}
      <form onSubmit={handleSubmit} className="mb-4 flex gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search entities…"
            className="w-full rounded-lg border border-gray-700 bg-gray-900 py-2.5 pl-10 pr-4 text-sm text-gray-200 placeholder:text-gray-500 focus:border-brand-500 focus:outline-none"
          />
        </div>

        {/* Mode toggle */}
        <select
          value={mode}
          onChange={(e) => setMode(e.target.value as "local" | "global")}
          className="rounded-lg border border-gray-700 bg-gray-900 px-3 py-2.5 text-sm text-gray-200 focus:border-brand-500 focus:outline-none"
        >
          <option value="local">Local</option>
          <option value="global">Global</option>
        </select>

        <button
          type="submit"
          disabled={!isConnected || loading || !query.trim()}
          className="rounded-lg bg-brand-600 px-5 py-2.5 text-sm text-white hover:bg-brand-500 disabled:opacity-50"
        >
          Query
        </button>
      </form>

      {error && <ErrorBanner error={error} />}

      {loading ? (
        <div className="flex flex-1 items-center justify-center">
          <Spinner />
        </div>
      ) : entities.length === 0 ? (
        <EmptyState message="Run a query to explore the knowledge graph" />
      ) : (
        <div className="flex flex-1 gap-4 overflow-hidden">
          {/* Graph visualization */}
          <div className="flex-1">
            <GraphPanel entities={entities} relations={relations} />
          </div>

          {/* Entity sidebar */}
          <aside className="w-72 space-y-2 overflow-y-auto">
            <h3 className="mb-2 text-sm font-semibold text-gray-300">
              Entities ({entities.length})
            </h3>
            {entities.map((ent) => (
              <EntityCard key={ent.name} entity={ent} />
            ))}
          </aside>
        </div>
      )}
    </div>
  );
}

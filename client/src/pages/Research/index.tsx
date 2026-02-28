/**
 * Research page — generate deep research reports.
 */

import { useState, useCallback } from "react";
import { Microscope } from "lucide-react";
import { useAppStore } from "../../store";
import { researchReport } from "../../lib/mcp/tools";
import { ReportView } from "../../components/research";
import { Spinner } from "../../components/ui";
import { ErrorBanner, EmptyState } from "../../components/ui/feedback";
import type { ResearchResponse } from "../../types/research";

export default function ResearchPage() {
  const { isConnected } = useAppStore();
  const [topic, setTopic] = useState("");
  const [depth, setDepth] = useState<"quick" | "standard" | "deep">("standard");
  const [report, setReport] = useState<ResearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleResearch = useCallback(
    async (e: React.FormEvent) => {
      e.preventDefault();
      const trimmed = topic.trim();
      if (!trimmed) return;

      setLoading(true);
      setError(null);
      setReport(null);

      try {
        const result = await researchReport(trimmed, depth);
        setReport(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Research failed");
      } finally {
        setLoading(false);
      }
    },
    [topic, depth],
  );

  return (
    <div className="mx-auto max-w-4xl animate-fade-in">
      <header className="mb-6">
        <h1 className="text-2xl font-bold text-white">Research</h1>
        <p className="mt-1 text-sm text-gray-400">
          Generate deep research reports on any topic
        </p>
      </header>

      {/* Input */}
      <form onSubmit={handleResearch} className="mb-6 space-y-3">
        <div className="flex gap-2">
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Enter a research topic…"
            className="flex-1 rounded-lg border border-gray-700 bg-gray-900 px-4 py-2.5 text-sm text-gray-200 placeholder:text-gray-500 focus:border-brand-500 focus:outline-none"
          />
          <select
            value={depth}
            onChange={(e) =>
              setDepth(e.target.value as "quick" | "standard" | "deep")
            }
            className="rounded-lg border border-gray-700 bg-gray-900 px-3 py-2.5 text-sm text-gray-200 focus:border-brand-500 focus:outline-none"
          >
            <option value="quick">Quick</option>
            <option value="standard">Standard</option>
            <option value="deep">Deep</option>
          </select>
          <button
            type="submit"
            disabled={!isConnected || loading || !topic.trim()}
            className="flex items-center gap-2 rounded-lg bg-brand-600 px-5 py-2.5 text-sm text-white hover:bg-brand-500 disabled:opacity-50"
          >
            <Microscope className="h-4 w-4" />
            Research
          </button>
        </div>
      </form>

      {error && <ErrorBanner error={error} />}

      {loading ? (
        <div className="flex flex-col items-center gap-3 py-12">
          <Spinner />
          <p className="text-sm text-gray-400">
            Researching… this may take a minute
          </p>
        </div>
      ) : report ? (
        <ReportView report={report} />
      ) : (
        <EmptyState message="Enter a topic and click Research to generate a report" />
      )}
    </div>
  );
}

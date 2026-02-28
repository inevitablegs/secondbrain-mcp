/**
 * List of research sources with links.
 */

import { ExternalLink } from "lucide-react";
import type { ResearchSource } from "../../types/research";

export interface SourceListProps {
  sources: ResearchSource[];
}

export default function SourceList({ sources }: SourceListProps) {
  if (sources.length === 0) return null;

  return (
    <ul className="space-y-2">
      {sources.map((src, i) => (
        <li
          key={`${src.url}-${i}`}
          className="flex items-start gap-2 rounded-md border border-gray-800 bg-gray-900 p-3"
        >
          <ExternalLink className="mt-0.5 h-4 w-4 flex-shrink-0 text-gray-500" />
          <div className="min-w-0 flex-1">
            <a
              href={src.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-sm text-brand-400 hover:underline"
            >
              {src.title || src.url}
            </a>
            {src.snippet && (
              <p className="mt-1 line-clamp-2 text-xs text-gray-400">
                {src.snippet}
              </p>
            )}
          </div>
        </li>
      ))}
    </ul>
  );
}

export { SourceList };

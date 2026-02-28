/**
 * Rendered research report with markdown.
 */

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ResearchResponse } from "../../types/research";
import SourceList from "./SourceList";

export interface ReportViewProps {
  report: ResearchResponse;
}

export default function ReportView({ report }: ReportViewProps) {
  return (
    <div className="space-y-6">
      <article className="prose prose-invert prose-sm max-w-none">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {report.report}
        </ReactMarkdown>
      </article>

      {report.sources.length > 0 && (
        <section>
          <h3 className="mb-3 text-sm font-semibold text-gray-300">Sources</h3>
          <SourceList sources={report.sources} />
        </section>
      )}
    </div>
  );
}

export { ReportView };

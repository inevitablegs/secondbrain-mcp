/**
 * Single chat / search result message bubble.
 */

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import clsx from "clsx";

export interface ChatMessageProps {
  role: "user" | "assistant";
  content: string;
  timestamp?: string;
}

export default function ChatMessage({
  role,
  content,
  timestamp,
}: ChatMessageProps) {
  const isUser = role === "user";

  return (
    <div
      className={clsx(
        "flex w-full gap-3",
        isUser ? "justify-end" : "justify-start",
      )}
    >
      <div
        className={clsx(
          "max-w-[80%] rounded-xl px-4 py-3",
          isUser
            ? "bg-brand-600/30 text-gray-100"
            : "border border-gray-800 bg-gray-900 text-gray-200",
        )}
      >
        <div className="prose prose-invert prose-sm max-w-none">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
        </div>
        {timestamp && (
          <p className="mt-1 text-right text-[10px] text-gray-500">
            {timestamp}
          </p>
        )}
      </div>
    </div>
  );
}

export { ChatMessage };

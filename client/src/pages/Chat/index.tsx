/**
 * Chat / Search page — semantic search + memory management.
 */

import { useState, useRef, useEffect, useCallback } from "react";
import { Trash2 } from "lucide-react";
import { useChatStore, useAppStore } from "../../store";
import { ChatMessage, ChatInput } from "../../components/chat";
import { Spinner } from "../../components/ui";
import { ErrorBanner, EmptyState } from "../../components/ui/feedback";

interface ChatEntry {
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

export default function ChatPage() {
  const { isConnected } = useAppStore();
  const {
    searchLoading,
    searchError,
    memories,
    memoriesLoading,
    search,
    loadMemories,
    storeMemory,
    deleteMemory,
  } = useChatStore();

  const [history, setHistory] = useState<ChatEntry[]>([]);
  const [tab, setTab] = useState<"search" | "memory">("search");
  const [memoryInput, setMemoryInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadMemories();
  }, [loadMemories]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [history]);

  const handleSearch = useCallback(
    async (query: string) => {
      const now = new Date().toLocaleTimeString();
      setHistory((h) => [...h, { role: "user", content: query, timestamp: now }]);

      await search(query);

      const results = useChatStore.getState().searchResults;
      const resultText =
        results.length > 0
          ? results
              .map(
                (r, i) =>
                  `**${i + 1}.** ${r.content}\n*(similarity: ${r.similarity.toFixed(2)}${r.document_title ? `, source: ${r.document_title}` : ""})*`,
              )
              .join("\n\n")
          : "No results found.";

      setHistory((h) => [
        ...h,
        { role: "assistant", content: resultText, timestamp: new Date().toLocaleTimeString() },
      ]);
    },
    [search],
  );

  const handleStoreMemory = useCallback(async () => {
    const trimmed = memoryInput.trim();
    if (!trimmed) return;
    await storeMemory(trimmed);
    setMemoryInput("");
    loadMemories();
  }, [memoryInput, storeMemory, loadMemories]);

  return (
    <div className="mx-auto flex h-full max-w-4xl flex-col animate-fade-in">
      <header className="mb-4">
        <h1 className="text-2xl font-bold text-white">Chat</h1>
        <p className="mt-1 text-sm text-gray-400">
          Search your knowledge base and manage memories
        </p>
      </header>

      {/* Tabs */}
      <div className="mb-4 flex gap-4 border-b border-gray-800">
        <button
          type="button"
          onClick={() => setTab("search")}
          className={`pb-2 text-sm font-medium transition-colors ${
            tab === "search"
              ? "border-b-2 border-brand-500 text-brand-400"
              : "text-gray-400 hover:text-gray-200"
          }`}
        >
          Search
        </button>
        <button
          type="button"
          onClick={() => setTab("memory")}
          className={`pb-2 text-sm font-medium transition-colors ${
            tab === "memory"
              ? "border-b-2 border-brand-500 text-brand-400"
              : "text-gray-400 hover:text-gray-200"
          }`}
        >
          Memories ({memories.length})
        </button>
      </div>

      {tab === "search" ? (
        <>
          {/* Chat history */}
          <div className="flex-1 space-y-4 overflow-y-auto pb-4">
            {history.length === 0 && (
              <EmptyState message="Ask a question to search your knowledge base" />
            )}
            {history.map((msg, i) => (
              <ChatMessage key={i} role={msg.role} content={msg.content} timestamp={msg.timestamp} />
            ))}
            {searchLoading && (
              <div className="flex justify-center py-4">
                <Spinner />
              </div>
            )}
            {searchError && <ErrorBanner error={searchError} />}
            <div ref={bottomRef} />
          </div>

          {/* Input */}
          <div className="border-t border-gray-800 pt-4">
            <ChatInput
              onSend={handleSearch}
              disabled={!isConnected || searchLoading}
              placeholder="Search your knowledge…"
            />
          </div>
        </>
      ) : (
        /* Memory tab */
        <div className="flex-1 space-y-4 overflow-y-auto">
          {/* Store memory */}
          <div className="flex gap-2">
            <input
              type="text"
              value={memoryInput}
              onChange={(e) => setMemoryInput(e.target.value)}
              placeholder="Store a new memory…"
              className="flex-1 rounded-lg border border-gray-700 bg-gray-900 px-4 py-2 text-sm text-gray-200 placeholder:text-gray-500 focus:border-brand-500 focus:outline-none"
              onKeyDown={(e) => e.key === "Enter" && handleStoreMemory()}
            />
            <button
              type="button"
              onClick={handleStoreMemory}
              disabled={!memoryInput.trim()}
              className="rounded-lg bg-brand-600 px-4 py-2 text-sm text-white hover:bg-brand-500 disabled:opacity-50"
            >
              Save
            </button>
          </div>

          {memoriesLoading ? (
            <div className="flex justify-center py-8">
              <Spinner />
            </div>
          ) : memories.length === 0 ? (
            <EmptyState message="No memories stored yet" />
          ) : (
            <ul className="space-y-2">
              {memories.map((mem) => (
                <li
                  key={mem.memory_id}
                  className="flex items-start gap-3 rounded-lg border border-gray-800 bg-gray-900 p-3"
                >
                  <p className="flex-1 text-sm text-gray-200">{mem.content}</p>
                  <button
                    type="button"
                    onClick={() => deleteMemory(mem.memory_id)}
                    className="flex-shrink-0 text-gray-500 hover:text-red-400"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}

/**
 * Upload / Ingest page — upload documents into the knowledge base.
 */

import { useState, useCallback, useRef } from "react";
import { Upload, FileText, CheckCircle2, AlertCircle } from "lucide-react";
import { useAppStore } from "../../store";
import { Spinner } from "../../components/ui";
import { API_CONFIG } from "../../config/api";
import type { IngestResult } from "../../types/research";

interface UploadStatus {
  filename: string;
  status: "pending" | "uploading" | "success" | "error";
  message?: string;
  result?: IngestResult;
}

export default function UploadPage() {
  const { isConnected, serverUrl } = useAppStore();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [textContent, setTextContent] = useState("");
  const [textTitle, setTextTitle] = useState("");
  const [uploads, setUploads] = useState<UploadStatus[]>([]);
  const [tab, setTab] = useState<"file" | "text">("file");

  const handleFileChange = useCallback(
    async (e: React.ChangeEvent<HTMLInputElement>) => {
      const files = e.target.files;
      if (!files) return;

      for (const file of Array.from(files)) {
        if (file.size > API_CONFIG.MAX_UPLOAD_SIZE) {
          setUploads((prev) => [
            ...prev,
            {
              filename: file.name,
              status: "error",
              message: `File too large (max ${API_CONFIG.MAX_UPLOAD_SIZE / 1024 / 1024}MB)`,
            },
          ]);
          continue;
        }

        setUploads((prev) => [
          ...prev,
          { filename: file.name, status: "uploading" },
        ]);

        try {
          const text = await file.text();
          const resp = await fetch(`${serverUrl}/api/v1/ingest`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ content: text, title: file.name, source: "upload" }),
            signal: AbortSignal.timeout(API_CONFIG.UPLOAD_TIMEOUT),
          });
          if (!resp.ok) throw new Error(`${resp.status}`);
          const result: IngestResult = await resp.json();

          setUploads((prev) =>
            prev.map((u) =>
              u.filename === file.name
                ? { ...u, status: "success", result }
                : u,
            ),
          );
        } catch (err) {
          setUploads((prev) =>
            prev.map((u) =>
              u.filename === file.name
                ? {
                    ...u,
                    status: "error",
                    message:
                      err instanceof Error ? err.message : "Upload failed",
                  }
                : u,
            ),
          );
        }
      }

      // Reset input
      if (fileInputRef.current) fileInputRef.current.value = "";
    },
    [],
  );

  const handleTextSubmit = useCallback(
    async (e: React.FormEvent) => {
      e.preventDefault();
      const content = textContent.trim();
      if (!content) return;

      const title = textTitle.trim() || "Untitled";
      setUploads((prev) => [
        ...prev,
        { filename: title, status: "uploading" },
      ]);

      try {
        const resp = await fetch(`${serverUrl}/api/v1/ingest`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ content, title, source: "manual" }),
          signal: AbortSignal.timeout(API_CONFIG.UPLOAD_TIMEOUT),
        });
        if (!resp.ok) throw new Error(`${resp.status}`);
        const result: IngestResult = await resp.json();
        setUploads((prev) =>
          prev.map((u) =>
            u.filename === title ? { ...u, status: "success", result } : u,
          ),
        );
        setTextContent("");
        setTextTitle("");
      } catch (err) {
        setUploads((prev) =>
          prev.map((u) =>
            u.filename === title
              ? {
                  ...u,
                  status: "error",
                  message:
                    err instanceof Error ? err.message : "Ingestion failed",
                }
              : u,
          ),
        );
      }
    },
    [textContent, textTitle],
  );

  return (
    <div className="mx-auto max-w-3xl animate-fade-in">
      <header className="mb-6">
        <h1 className="text-2xl font-bold text-white">Upload</h1>
        <p className="mt-1 text-sm text-gray-400">
          Add documents to your knowledge base
        </p>
      </header>

      {/* Tabs */}
      <div className="mb-6 flex gap-4 border-b border-gray-800">
        <button
          type="button"
          onClick={() => setTab("file")}
          className={`pb-2 text-sm font-medium transition-colors ${
            tab === "file"
              ? "border-b-2 border-brand-500 text-brand-400"
              : "text-gray-400 hover:text-gray-200"
          }`}
        >
          File Upload
        </button>
        <button
          type="button"
          onClick={() => setTab("text")}
          className={`pb-2 text-sm font-medium transition-colors ${
            tab === "text"
              ? "border-b-2 border-brand-500 text-brand-400"
              : "text-gray-400 hover:text-gray-200"
          }`}
        >
          Paste Text
        </button>
      </div>

      {tab === "file" ? (
        <div
          className="flex cursor-pointer flex-col items-center gap-4 rounded-lg border-2 border-dashed border-gray-700 bg-gray-900/50 p-12 transition-colors hover:border-brand-500/50"
          onClick={() => fileInputRef.current?.click()}
        >
          <Upload className="h-10 w-10 text-gray-500" />
          <div className="text-center">
            <p className="text-sm text-gray-300">
              Click to upload or drag files here
            </p>
            <p className="mt-1 text-xs text-gray-500">
              Supported: {API_CONFIG.SUPPORTED_FILE_TYPES.join(", ")}
            </p>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            multiple
            accept={API_CONFIG.SUPPORTED_FILE_TYPES.join(",")}
            onChange={handleFileChange}
            className="hidden"
          />
        </div>
      ) : (
        <form onSubmit={handleTextSubmit} className="space-y-3">
          <input
            type="text"
            value={textTitle}
            onChange={(e) => setTextTitle(e.target.value)}
            placeholder="Title (optional)"
            className="w-full rounded-lg border border-gray-700 bg-gray-900 px-4 py-2.5 text-sm text-gray-200 placeholder:text-gray-500 focus:border-brand-500 focus:outline-none"
          />
          <textarea
            value={textContent}
            onChange={(e) => setTextContent(e.target.value)}
            placeholder="Paste your text content here…"
            rows={10}
            className="w-full rounded-lg border border-gray-700 bg-gray-900 px-4 py-3 text-sm text-gray-200 placeholder:text-gray-500 focus:border-brand-500 focus:outline-none"
          />
          <button
            type="submit"
            disabled={!isConnected || !textContent.trim()}
            className="rounded-lg bg-brand-600 px-5 py-2.5 text-sm text-white hover:bg-brand-500 disabled:opacity-50"
          >
            Ingest Text
          </button>
        </form>
      )}

      {/* Upload history */}
      {uploads.length > 0 && (
        <section className="mt-8">
          <h3 className="mb-3 text-sm font-semibold text-gray-300">
            Upload History
          </h3>
          <ul className="space-y-2">
            {uploads.map((u, i) => (
              <li
                key={`${u.filename}-${i}`}
                className="flex items-center gap-3 rounded-lg border border-gray-800 bg-gray-900 p-3"
              >
                {u.status === "uploading" && <Spinner />}
                {u.status === "success" && (
                  <CheckCircle2 className="h-5 w-5 text-green-400" />
                )}
                {u.status === "error" && (
                  <AlertCircle className="h-5 w-5 text-red-400" />
                )}
                {u.status === "pending" && (
                  <FileText className="h-5 w-5 text-gray-500" />
                )}
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm text-gray-200">
                    {u.filename}
                  </p>
                  {u.message && (
                    <p className="text-xs text-red-400">{u.message}</p>
                  )}
                  {u.result && (
                    <p className="text-xs text-green-400">
                      {u.result.chunks} chunks stored
                    </p>
                  )}
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

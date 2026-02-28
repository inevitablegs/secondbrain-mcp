/**
 * Settings page — server URL, inference provider, cache management.
 */

import { useState, useCallback } from "react";
import { Save, Trash2, RefreshCw } from "lucide-react";
import { useAppStore } from "../../store";
import { cacheClear } from "../../lib/storage/cache";
import { API_CONFIG } from "../../config/api";
import { APP_NAME, APP_VERSION } from "../../config/constants";

export default function SettingsPage() {
  const { serverUrl, inferenceProvider, isConnected, checkHealth } =
    useAppStore();
  const setServerUrl = useAppStore((s) => s.setServerUrl);
  const setInferenceProvider = useAppStore((s) => s.setInferenceProvider);

  const [urlDraft, setUrlDraft] = useState(serverUrl);
  const [providerDraft, setProviderDraft] = useState(inferenceProvider);
  const [saved, setSaved] = useState(false);
  const [clearing, setClearing] = useState(false);

  const handleSave = useCallback(() => {
    setServerUrl(urlDraft);
    setInferenceProvider(providerDraft);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
    // Re-check health with new URL
    setTimeout(checkHealth, 200);
  }, [urlDraft, providerDraft, setServerUrl, setInferenceProvider, checkHealth]);

  const handleClearCache = useCallback(async () => {
    setClearing(true);
    try {
      await cacheClear();
    } finally {
      setClearing(false);
    }
  }, []);

  return (
    <div className="mx-auto max-w-2xl animate-fade-in">
      <header className="mb-8">
        <h1 className="text-2xl font-bold text-white">Settings</h1>
        <p className="mt-1 text-sm text-gray-400">
          Configure {APP_NAME} v{APP_VERSION}
        </p>
      </header>

      <div className="space-y-8">
        {/* Server */}
        <section className="space-y-4 rounded-lg border border-gray-800 bg-gray-900 p-6">
          <h2 className="text-lg font-semibold text-gray-200">Server</h2>

          <div>
            <label className="mb-1 block text-sm text-gray-400">
              Server URL
            </label>
            <input
              type="url"
              value={urlDraft}
              onChange={(e) => setUrlDraft(e.target.value)}
              placeholder={API_CONFIG.DEFAULT_SERVER_URL}
              className="w-full rounded-lg border border-gray-700 bg-gray-950 px-4 py-2.5 text-sm text-gray-200 placeholder:text-gray-600 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="mb-1 block text-sm text-gray-400">
              Inference Provider
            </label>
            <select
              value={providerDraft}
              onChange={(e) => setProviderDraft(e.target.value)}
              className="w-full rounded-lg border border-gray-700 bg-gray-950 px-4 py-2.5 text-sm text-gray-200 focus:border-brand-500 focus:outline-none"
            >
              <option value="ollama">Ollama (Local)</option>
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
            </select>
          </div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={handleSave}
              className="flex items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm text-white hover:bg-brand-500"
            >
              <Save className="h-4 w-4" />
              {saved ? "Saved!" : "Save"}
            </button>
            <button
              type="button"
              onClick={checkHealth}
              className="flex items-center gap-2 rounded-lg border border-gray-700 px-4 py-2 text-sm text-gray-300 hover:bg-gray-800"
            >
              <RefreshCw className="h-4 w-4" />
              Test Connection
            </button>
            <span
              className={`ml-auto text-xs ${isConnected ? "text-green-400" : "text-red-400"}`}
            >
              {isConnected ? "Connected" : "Disconnected"}
            </span>
          </div>
        </section>

        {/* Cache */}
        <section className="space-y-4 rounded-lg border border-gray-800 bg-gray-900 p-6">
          <h2 className="text-lg font-semibold text-gray-200">Cache</h2>
          <p className="text-sm text-gray-400">
            Clear the local IndexedDB cache. Search results and other cached
            data will be re-fetched from the server.
          </p>
          <button
            type="button"
            onClick={handleClearCache}
            disabled={clearing}
            className="flex items-center gap-2 rounded-lg border border-red-800 px-4 py-2 text-sm text-red-400 hover:bg-red-900/20 disabled:opacity-50"
          >
            <Trash2 className="h-4 w-4" />
            {clearing ? "Clearing…" : "Clear Cache"}
          </button>
        </section>

        {/* About */}
        <section className="rounded-lg border border-gray-800 bg-gray-900 p-6">
          <h2 className="mb-2 text-lg font-semibold text-gray-200">About</h2>
          <p className="text-sm text-gray-400">
            {APP_NAME} v{APP_VERSION} — Your AI-powered second brain.
          </p>
        </section>
      </div>
    </div>
  );
}

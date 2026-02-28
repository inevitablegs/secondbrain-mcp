/**
 * Embedding web worker — offloads text chunking / hashing to a
 * background thread so the UI stays responsive during ingestion.
 *
 * For MVP this is a placeholder. A real implementation would load a
 * WASM tokenizer or call a local ONNX runtime.
 *
 * Messages IN  → { type: "CHUNK", payload: { text: string; chunkSize?: number } }
 * Messages OUT → { type: "CHUNK_RESULT", payload: { chunks: string[]; hashes: string[] } }
 */

async function hashText(text: string): Promise<string> {
  const buf = new TextEncoder().encode(text);
  const digest = await crypto.subtle.digest("SHA-256", buf);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function chunkText(text: string, size = 512): string[] {
  const chunks: string[] = [];
  for (let i = 0; i < text.length; i += size) {
    chunks.push(text.slice(i, i + size));
  }
  return chunks;
}

self.addEventListener("message", async (e: MessageEvent) => {
  const { type, payload } = e.data ?? {};
  if (type === "CHUNK") {
    const { text, chunkSize } = payload as {
      text: string;
      chunkSize?: number;
    };
    const chunks = chunkText(text, chunkSize);
    const hashes = await Promise.all(chunks.map(hashText));
    self.postMessage({ type: "CHUNK_RESULT", payload: { chunks, hashes } });
  }
});

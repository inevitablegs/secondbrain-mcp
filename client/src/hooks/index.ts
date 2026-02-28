import { useEffect, useRef, useState, useCallback } from "react";

// ─── useDebounce ─────────────────────────────────────────────────

export function useDebounce<T>(value: T, delay = 300): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const timer = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);
  return debounced;
}

// ─── useInterval ─────────────────────────────────────────────────

export function useInterval(callback: () => void, delay: number | null) {
  const saved = useRef(callback);
  useEffect(() => {
    saved.current = callback;
  }, [callback]);
  useEffect(() => {
    if (delay === null) return;
    const id = setInterval(() => saved.current(), delay);
    return () => clearInterval(id);
  }, [delay]);
}

// ─── useDocumentVisibility ───────────────────────────────────────

export function useDocumentVisibility(): boolean {
  const [visible, setVisible] = useState(!document.hidden);
  useEffect(() => {
    const h = () => setVisible(!document.hidden);
    document.addEventListener("visibilitychange", h);
    return () => document.removeEventListener("visibilitychange", h);
  }, []);
  return visible;
}

// ─── useLocalStorage ─────────────────────────────────────────────

export function useLocalStorage<T>(
  key: string,
  initial: T,
): [T, (v: T) => void] {
  const [stored, setStored] = useState<T>(() => {
    try {
      const item = localStorage.getItem(key);
      return item ? JSON.parse(item) : initial;
    } catch {
      return initial;
    }
  });

  const setValue = useCallback(
    (value: T) => {
      setStored(value);
      try {
        localStorage.setItem(key, JSON.stringify(value));
      } catch {
        /* quota exceeded */
      }
    },
    [key],
  );

  return [stored, setValue];
}

// ─── useAsyncCallback ────────────────────────────────────────────

export function useAsyncCallback<
  T extends (...args: never[]) => Promise<unknown>,
>(fn: T): [T, boolean] {
  const [loading, setLoading] = useState(false);
  const mounted = useRef(true);

  useEffect(
    () => () => {
      mounted.current = false;
    },
    [],
  );

  const wrapped = useCallback(
    async (...args: Parameters<T>) => {
      setLoading(true);
      try {
        return await fn(...args);
      } finally {
        if (mounted.current) setLoading(false);
      }
    },
    [fn],
  ) as T;

  return [wrapped, loading];
}

// ─── useSync (web worker) ────────────────────────────────────────

export function useSync(serverUrl: string) {
  const workerRef = useRef<Worker | null>(null);
  const visible = useDocumentVisibility();

  useEffect(() => {
    const worker = new Worker(
      new URL("../workers/sync.worker.ts", import.meta.url),
      { type: "module" },
    );
    workerRef.current = worker;
    worker.postMessage({ type: "SET_SERVER_URL", payload: serverUrl });
    worker.postMessage({ type: "SET_INTERVAL" });

    return () => {
      worker.postMessage({ type: "STOP" });
      worker.terminate();
    };
  }, [serverUrl]);

  useEffect(() => {
    const w = workerRef.current;
    if (!w) return;
    w.postMessage({ type: visible ? "SET_INTERVAL" : "STOP" });
  }, [visible]);
}

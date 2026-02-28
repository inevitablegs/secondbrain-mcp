/**
 * ErrorBanner — displays a red card with an error message.
 * Accepts either `message` or `error` prop for convenience.
 */

export function ErrorBanner({ message, error }: { message?: string; error?: string }) {
  const text = message ?? error ?? "An error occurred";
  return (
    <div className="rounded-lg border border-red-800/30 bg-red-950/20 p-4">
      <p className="text-sm text-red-400">{text}</p>
    </div>
  );
}

/**
 * EmptyState — centered message when a list is empty.
 */

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="text-center text-gray-500 py-12">{message}</div>
  );
}

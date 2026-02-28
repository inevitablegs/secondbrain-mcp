/**
 * Chat / search input bar with submit button.
 */

import { useState, useCallback, type FormEvent } from "react";
import { Send } from "lucide-react";
import clsx from "clsx";

export interface ChatInputProps {
  onSend: (message: string) => void;
  placeholder?: string;
  disabled?: boolean;
}

export default function ChatInput({
  onSend,
  placeholder = "Ask anything…",
  disabled = false,
}: ChatInputProps) {
  const [value, setValue] = useState("");

  const handleSubmit = useCallback(
    (e: FormEvent) => {
      e.preventDefault();
      const trimmed = value.trim();
      if (!trimmed || disabled) return;
      onSend(trimmed);
      setValue("");
    },
    [value, disabled, onSend],
  );

  return (
    <form onSubmit={handleSubmit} className="flex gap-2">
      <input
        type="text"
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder={placeholder}
        disabled={disabled}
        className={clsx(
          "flex-1 rounded-lg border border-gray-700 bg-gray-900 px-4 py-2.5 text-sm text-gray-200",
          "placeholder:text-gray-500 focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500/50",
          "disabled:opacity-50",
        )}
      />
      <button
        type="submit"
        disabled={disabled || !value.trim()}
        className={clsx(
          "flex items-center justify-center rounded-lg bg-brand-600 px-4 py-2.5 text-white transition-colors",
          "hover:bg-brand-500 disabled:cursor-not-allowed disabled:opacity-50",
        )}
      >
        <Send className="h-4 w-4" />
      </button>
    </form>
  );
}

export { ChatInput };

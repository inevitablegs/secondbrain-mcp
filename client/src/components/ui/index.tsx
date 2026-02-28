/**
 * Reusable UI primitives — Button, Spinner, Badge.
 */

import clsx from "clsx";
import { Loader2 } from "lucide-react";

// ─── Spinner ─────────────────────────────────────────────────────

export function Spinner({ className }: { className?: string }) {
  return <Loader2 className={clsx("h-4 w-4 animate-spin", className)} />;
}

// ─── Button ──────────────────────────────────────────────────────

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "danger" | "ghost";
  loading?: boolean;
}

export function Button({
  variant = "primary",
  loading,
  children,
  className,
  disabled,
  ...rest
}: ButtonProps) {
  const base: Record<string, string> = {
    primary: "btn-primary",
    secondary: "btn-secondary",
    danger:
      "px-4 py-2 text-xs bg-red-900/30 text-red-400 border border-red-800 rounded-lg hover:bg-red-900/50 transition-colors",
    ghost:
      "px-3 py-2 text-xs bg-gray-800 text-gray-400 rounded-lg hover:bg-gray-700",
  };

  return (
    <button
      className={clsx(base[variant], className)}
      disabled={disabled || loading}
      {...rest}
    >
      {loading ? <Spinner /> : children}
    </button>
  );
}

// ─── Badge ───────────────────────────────────────────────────────

export function Badge({
  children,
  color = "gray",
}: {
  children: React.ReactNode;
  color?: string;
}) {
  return (
    <span
      className="px-1.5 py-0.5 rounded text-[10px] font-medium"
      style={{ backgroundColor: `${color}22`, color }}
    >
      {children}
    </span>
  );
}

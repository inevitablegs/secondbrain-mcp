/**
 * Single task row with inline editing capabilities.
 */

import { useState } from "react";
import { CheckCircle2, Circle, Clock, AlertTriangle } from "lucide-react";
import clsx from "clsx";
import type { Task } from "../../types/task";
import { useTaskStore } from "../../store";

const STATUS_ICON: Record<Task["status"], React.FC<{ className?: string }>> = {
  pending: Circle,
  in_progress: Clock,
  done: CheckCircle2,
  cancelled: Circle,
};

const PRIORITY_CLASSES: Record<Task["priority"], string> = {
  critical: "text-red-500",
  high: "text-red-400",
  low: "text-gray-400",
  medium: "text-yellow-400",
};

export interface TaskItemProps {
  task: Task;
}

export default function TaskItem({ task }: TaskItemProps) {
  const updateTask = useTaskStore((s) => s.updateTask);
  const [busy, setBusy] = useState(false);

  const StatusIcon = STATUS_ICON[task.status];

  async function cycleStatus() {
    const next: Record<Task["status"], Task["status"]> = {
      pending: "in_progress",
      in_progress: "done",
      done: "pending",
      cancelled: "pending",
    };
    setBusy(true);
    try {
      await updateTask(task.task_id, { status: next[task.status] });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div
      className={clsx(
        "flex items-center gap-3 rounded-lg border border-gray-800 bg-gray-900 px-4 py-3 transition-colors",
        task.status === "done" && "opacity-60",
      )}
    >
      <button
        type="button"
        disabled={busy}
        onClick={cycleStatus}
        className="flex-shrink-0 text-gray-400 hover:text-brand-400 disabled:opacity-50"
        title={`Status: ${task.status}`}
      >
        <StatusIcon className="h-5 w-5" />
      </button>

      <div className="min-w-0 flex-1">
        <p
          className={clsx(
            "text-sm text-gray-200",
            task.status === "done" && "line-through",
          )}
        >
          {task.title}
        </p>
        {task.description && (
          <p className="mt-0.5 line-clamp-1 text-xs text-gray-500">
            {task.description}
          </p>
        )}
      </div>

      <span className={clsx("text-xs", PRIORITY_CLASSES[task.priority])}>
        <AlertTriangle className="inline h-3.5 w-3.5" /> {task.priority}
      </span>
    </div>
  );
}

export { TaskItem };

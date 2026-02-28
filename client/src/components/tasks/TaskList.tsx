/**
 * Filterable task list.
 */

import { useState } from "react";
import clsx from "clsx";
import type { Task } from "../../types/task";
import TaskItem from "./TaskItem";
import { EmptyState } from "../ui/feedback";

type FilterStatus = "all" | Task["status"];

const FILTERS: { value: FilterStatus; label: string }[] = [
  { value: "all", label: "All" },
  { value: "pending", label: "Pending" },
  { value: "in_progress", label: "In Progress" },
  { value: "done", label: "Done" },
];

export interface TaskListProps {
  tasks: Task[];
}

export default function TaskList({ tasks }: TaskListProps) {
  const [filter, setFilter] = useState<FilterStatus>("all");

  const filtered =
    filter === "all" ? tasks : tasks.filter((t) => t.status === filter);

  return (
    <div>
      {/* Filter tabs */}
      <div className="mb-4 flex gap-2">
        {FILTERS.map((f) => (
          <button
            key={f.value}
            type="button"
            onClick={() => setFilter(f.value)}
            className={clsx(
              "rounded-md px-3 py-1.5 text-xs font-medium transition-colors",
              filter === f.value
                ? "bg-brand-600/20 text-brand-400"
                : "text-gray-400 hover:text-gray-200",
            )}
          >
            {f.label}
          </button>
        ))}
      </div>

      {/* List */}
      {filtered.length === 0 ? (
        <EmptyState message="No tasks found" />
      ) : (
        <div className="flex flex-col gap-2">
          {filtered.map((task) => (
            <TaskItem key={task.task_id} task={task} />
          ))}
        </div>
      )}
    </div>
  );
}

export { TaskList };

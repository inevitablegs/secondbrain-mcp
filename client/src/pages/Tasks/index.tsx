/**
 * Tasks page — view and manage extracted tasks.
 */

import { useEffect } from "react";
import { useTaskStore } from "../../store";
import { TaskList } from "../../components/tasks";
import { Spinner } from "../../components/ui";
import { ErrorBanner } from "../../components/ui/feedback";

export default function TasksPage() {
  const { tasks, loading, error, loadTasks } = useTaskStore();

  useEffect(() => {
    loadTasks();
  }, [loadTasks]);

  return (
    <div className="mx-auto max-w-3xl animate-fade-in">
      <header className="mb-6">
        <h1 className="text-2xl font-bold text-white">Tasks</h1>
        <p className="mt-1 text-sm text-gray-400">
          Tasks extracted from your documents
        </p>
      </header>

      {error && <ErrorBanner error={error} />}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : (
        <TaskList tasks={tasks} />
      )}
    </div>
  );
}

/**
 * Dashboard page — overview stats, quick actions, recent activity.
 */

import { useEffect } from "react";
import { Link } from "react-router-dom";
import {
  MessageSquare,
  Upload,
  CheckSquare,
  Microscope,
  Network,
  Activity,
} from "lucide-react";
import { useAppStore, useChatStore, useTaskStore } from "../../store";

const quickLinks = [
  { to: "/chat", icon: MessageSquare, label: "Search Knowledge", color: "text-blue-400" },
  { to: "/upload", icon: Upload, label: "Upload Document", color: "text-green-400" },
  { to: "/tasks", icon: CheckSquare, label: "View Tasks", color: "text-yellow-400" },
  { to: "/research", icon: Microscope, label: "Research", color: "text-purple-400" },
  { to: "/knowledge", icon: Network, label: "Knowledge Graph", color: "text-pink-400" },
];

export default function DashboardPage() {
  const { isConnected, inferenceProvider } = useAppStore();
  const { memories } = useChatStore();
  const { tasks, loadTasks } = useTaskStore();

  useEffect(() => {
    loadTasks();
  }, [loadTasks]);

  const pendingCount = tasks.filter((t) => t.status === "pending").length;
  const inProgressCount = tasks.filter((t) => t.status === "in_progress").length;

  return (
    <div className="mx-auto max-w-5xl space-y-8 animate-fade-in">
      <header>
        <h1 className="text-2xl font-bold text-white">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-400">
          Your second brain at a glance
        </p>
      </header>

      {/* Status banner */}
      <div className="flex items-center gap-3 rounded-lg border border-gray-800 bg-gray-900 p-4">
        <Activity className="h-5 w-5 text-gray-400" />
        <div className="flex-1">
          <p className="text-sm text-gray-200">
            Server:{" "}
            <span className={isConnected ? "text-green-400" : "text-red-400"}>
              {isConnected ? "Connected" : "Offline"}
            </span>
          </p>
          {inferenceProvider && (
            <p className="text-xs text-gray-500">
              Inference: {inferenceProvider}
            </p>
          )}
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <StatCard label="Memories" value={memories.length} />
        <StatCard label="Total Tasks" value={tasks.length} />
        <StatCard label="Pending" value={pendingCount} />
        <StatCard label="In Progress" value={inProgressCount} />
      </div>

      {/* Quick links */}
      <section>
        <h2 className="mb-4 text-lg font-semibold text-gray-200">
          Quick Actions
        </h2>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
          {quickLinks.map(({ to, icon: Icon, label, color }) => (
            <Link
              key={to}
              to={to}
              className="flex flex-col items-center gap-2 rounded-lg border border-gray-800 bg-gray-900 p-4 transition-colors hover:border-gray-700 hover:bg-gray-800/80"
            >
              <Icon className={`h-6 w-6 ${color}`} />
              <span className="text-center text-xs text-gray-300">
                {label}
              </span>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg border border-gray-800 bg-gray-900 p-4">
      <p className="text-2xl font-bold text-white">{value}</p>
      <p className="text-xs text-gray-400">{label}</p>
    </div>
  );
}

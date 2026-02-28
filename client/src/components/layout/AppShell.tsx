/**
 * Application shell — sidebar navigation + main content outlet.
 */

import { Outlet, NavLink } from "react-router-dom";
import {
  Brain,
  MessageSquare,
  Upload,
  CheckSquare,
  Microscope,
  Network,
  Settings,
} from "lucide-react";
import clsx from "clsx";
import { useAppStore } from "../../store";
import { useEffect } from "react";
import { useInterval, useDocumentVisibility, useSync } from "../../hooks";
import { API_CONFIG } from "../../config/api";
import { APP_NAME } from "../../config/constants";

const navItems = [
  { to: "/", icon: Brain, label: "Dashboard" },
  { to: "/chat", icon: MessageSquare, label: "Chat" },
  { to: "/upload", icon: Upload, label: "Upload" },
  { to: "/tasks", icon: CheckSquare, label: "Tasks" },
  { to: "/research", icon: Microscope, label: "Research" },
  { to: "/knowledge", icon: Network, label: "Knowledge" },
  { to: "/settings", icon: Settings, label: "Settings" },
];

export default function AppShell() {
  const { isConnected, checkHealth, serverUrl } = useAppStore();
  const isVisible = useDocumentVisibility();

  useSync(serverUrl);

  useEffect(() => {
    checkHealth();
  }, [checkHealth]);

  useInterval(checkHealth, isVisible ? API_CONFIG.HEALTH_CHECK_INTERVAL : null);

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className="flex w-16 flex-col items-center border-r border-gray-800 bg-gray-900/80 py-4 lg:w-56">
        <div className="mb-8 flex items-center gap-2 px-3">
          <Brain className="h-8 w-8 text-brand-500" />
          <span className="hidden text-lg font-bold text-white lg:block">
            {APP_NAME}
          </span>
        </div>

        <nav className="flex flex-1 flex-col gap-1 px-2">
          {navItems.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              className={({ isActive }) =>
                clsx(
                  "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors",
                  isActive
                    ? "bg-brand-600/20 text-brand-400"
                    : "text-gray-400 hover:bg-gray-800 hover:text-gray-200",
                )
              }
            >
              <Icon className="h-5 w-5 flex-shrink-0" />
              <span className="hidden lg:block">{label}</span>
            </NavLink>
          ))}
        </nav>

        {/* Status */}
        <div className="mt-auto px-3 pb-2">
          <div className="flex items-center gap-2">
            <div
              className={clsx(
                "h-2.5 w-2.5 rounded-full",
                isConnected ? "bg-green-500" : "bg-red-500 animate-pulse-soft",
              )}
            />
            <span className="hidden text-xs text-gray-500 lg:block">
              {isConnected ? "Connected" : "Offline"}
            </span>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto p-6">
        <Outlet />
      </main>
    </div>
  );
}

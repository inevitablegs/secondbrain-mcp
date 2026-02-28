// ─── Task Types ───────────────────────────────────────────────────

export interface Task {
  task_id: string;
  title: string;
  description?: string;
  status: "pending" | "in_progress" | "done" | "cancelled";
  priority: "critical" | "high" | "medium" | "low";
  assignee?: string;
  due_date?: string;
  source_document_id?: string;
  created_at: string;
}

export interface TaskUpdateRequest {
  status?: Task["status"];
  priority?: Task["priority"];
  assignee?: string;
  due_date?: string;
}

import axios from "axios";

const API_BASE = "http://localhost:8000/focus";

export interface FocusSession {
  id: number;
  planned_minutes: number;
  actual_minutes: number | null;
  status: string;
  start_time: string;
  end_time: string | null;
  workspace_id: number | null;
  task_id: number | null;
}

export interface FocusAnalytics {
  today_minutes: number;
  weekly_minutes: number;
  monthly_minutes: number;
  avg_session_length: number;
  longest_session: number;
  trend_data: { date: string; minutes: number }[];
  workspace_distribution: { name: string; minutes: number }[];
  planned_vs_actual: { planned: number; actual: number };
}

export const startFocusSession = async (plannedMinutes: number, workspaceId?: number, taskId?: number): Promise<FocusSession> => {
  const response = await axios.post(`${API_BASE}/`, {
    planned_minutes: plannedMinutes,
    workspace_id: workspaceId,
    task_id: taskId
  });
  return response.data;
};

export const updateFocusSession = async (id: number, actualMinutes: number, status: string): Promise<FocusSession> => {
  const response = await axios.put(`${API_BASE}/${id}`, {
    actual_minutes: actualMinutes,
    status
  });
  return response.data;
};

export const getFocusAnalytics = async (): Promise<FocusAnalytics> => {
  const response = await axios.get(`${API_BASE}/analytics`);
  return response.data;
};

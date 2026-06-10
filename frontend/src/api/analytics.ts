import axios from "axios";

const API_BASE = "http://localhost:8000/analytics";

export interface Insight {
  type: "positive" | "negative" | "neutral";
  text: string;
}

export interface DashboardData {
  productivity_score: number;
  task_efficiency: number;
  habit_efficiency: number;
  current_streak: number;
  best_workspace: string | null;
}

export interface AnalyticsSnapshot {
  date: string;
  task_efficiency: number;
  habit_efficiency: number;
  productivity_score: number;
  productivity_delta: number;
  completed_tasks: number;
  missed_tasks: number;
  completed_habits: number;
  missed_habits: number;
  active_streaks: number;
  longest_streak: number;
}

export interface WorkspaceSnapshot {
  date: string;
  workspace_id: number;
  workspace_name: string;
  task_efficiency: number;
  habit_efficiency: number;
  overall_score: number;
}

export const getDashboard = async (): Promise<DashboardData> => {
  const response = await axios.get(`${API_BASE}/dashboard`);
  return response.data;
};

export const getDaily = async (limit: number = 1): Promise<AnalyticsSnapshot[]> => {
  const response = await axios.get(`${API_BASE}/daily?limit=${limit}`);
  return response.data;
};

export const getWeekly = async (): Promise<AnalyticsSnapshot[]> => {
  const response = await axios.get(`${API_BASE}/weekly`);
  return response.data;
};

export const getMonthly = async (): Promise<AnalyticsSnapshot[]> => {
  const response = await axios.get(`${API_BASE}/monthly`);
  return response.data;
};

export const getWorkspaces = async (days: number = 7) => {
  const response = await axios.get(`${API_BASE}/workspaces?days=${days}`);
  return response.data;
};

export const getInsights = async (): Promise<Insight[]> => {
  const response = await axios.get(`${API_BASE}/insights`);
  return response.data;
};

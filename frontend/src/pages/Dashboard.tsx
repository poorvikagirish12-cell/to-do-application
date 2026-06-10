import { useState, useEffect } from "react";
import axios from "axios";
import { CheckCircle2, ListTodo, Activity, Flame, Timer } from "lucide-react";
import { getFocusAnalytics } from "../api/focus";
import InsightsCard from "../components/analytics/InsightsCard";

interface DashboardData {
  productivity_score: number;
  today_tasks: number;
  completed_tasks: number;
  active_streaks: number;
  focus_hours_today: number;
  workspace_summary: any[];
}

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [focusScore, setFocusScore] = useState<number>(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [dashRes, focusRes] = await Promise.all([
          axios.get("http://127.0.0.1:8000/dashboard"),
          getFocusAnalytics()
        ]);
        setData(dashRes.data);
        
        // Calculate Focus Score
        const planned = focusRes.planned_vs_actual.planned;
        const actual = focusRes.planned_vs_actual.actual;
        const score = planned > 0 ? Math.round((actual / planned) * 100) : 0;
        setFocusScore(score);
        
        setLoading(false);
      } catch (err) {
        console.error(err);
        setError("Failed to load dashboard data. Is the backend running?");
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) {
    return <div className="flex h-full items-center justify-center text-gray-500">Loading dashboard...</div>;
  }

  if (error) {
    return <div className="flex h-full items-center justify-center text-danger font-medium">{error}</div>;
  }

  const statCards = [
    { title: "Productivity Score", value: `${data?.productivity_score}%`, icon: Activity, color: "text-primary", bg: "bg-primary/10" },
    { title: "Focus Score", value: `${focusScore}%`, icon: Timer, color: "text-pink-500", bg: "bg-pink-500/10" },
    { title: "Today's Tasks", value: data?.today_tasks, icon: ListTodo, color: "text-warning", bg: "bg-warning/10" },
    { title: "Completed Tasks", value: data?.completed_tasks, icon: CheckCircle2, color: "text-success", bg: "bg-success/10" },
    { title: "Active Streaks", value: data?.active_streaks, icon: Flame, color: "text-danger", bg: "bg-danger/10" },
  ];

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Good Morning!</h1>
        <p className="text-gray-500 dark:text-gray-400 mt-1">Here's your productivity snapshot for today.</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-6">
        {statCards.map((stat, idx) => (
          <div key={idx} className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 hover:shadow-md transition-shadow">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500 dark:text-gray-400">{stat.title}</p>
                <h3 className="text-2xl font-bold text-gray-900 dark:text-white mt-1">{stat.value}</h3>
              </div>
              <div className={`${stat.bg} p-3 rounded-xl`}>
                <stat.icon className={`w-6 h-6 ${stat.color}`} />
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-8">
        <InsightsCard limit={3} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 min-h-[300px]">
          <h2 className="text-lg font-bold text-gray-900 dark:text-white mb-4">Productivity Trend (Placeholder)</h2>
          <div className="flex items-center justify-center h-48 text-gray-400 border-2 border-dashed border-gray-200 dark:border-gray-700 rounded-xl">
            Chart.js goes here
          </div>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 min-h-[300px]">
          <h2 className="text-lg font-bold text-gray-900 dark:text-white mb-4">Workspaces</h2>
          <ul className="space-y-4">
            {data?.workspace_summary.map((w, idx) => (
              <li key={idx} className="flex items-center justify-between">
                <span className="text-gray-700 dark:text-gray-300 font-medium">{w.name}</span>
                <span className="text-sm bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 py-1 px-3 rounded-full">Active</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

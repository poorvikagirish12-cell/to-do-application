import { useState, useEffect } from "react";
import { getDashboard, getDaily, getWeekly, getMonthly, getWorkspaces, DashboardData, AnalyticsSnapshot, WorkspaceSnapshot } from "../api/analytics";
import ProductivityCard from "../components/analytics/ProductivityCard";
import EfficiencyCard from "../components/analytics/EfficiencyCard";
import StreakCard from "../components/analytics/StreakCard";
import TrendChart from "../components/analytics/TrendChart";
import EfficiencyChart from "../components/analytics/EfficiencyChart";
import WorkspaceChart from "../components/analytics/WorkspaceChart";
import InsightsCard from "../components/analytics/InsightsCard";
import WorkspaceLeaderboard from "../components/analytics/WorkspaceLeaderboard";
import CorrelationChart from "../components/analytics/CorrelationChart";
import { getRecentReviews, DailyReviewData } from "../api/reviews";

export default function AnalyticsPage() {
  const [loading, setLoading] = useState(true);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [dailySnapshot, setDailySnapshot] = useState<AnalyticsSnapshot | null>(null);
  const [weeklyTrend, setWeeklyTrend] = useState<AnalyticsSnapshot[]>([]);
  const [monthlyTrend, setMonthlyTrend] = useState<AnalyticsSnapshot[]>([]);
  const [workspaces, setWorkspaces] = useState<WorkspaceSnapshot[]>([]);
  const [weeklyReviews, setWeeklyReviews] = useState<DailyReviewData[]>([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const [dash, daily, weekly, monthly, ws, reviews] = await Promise.all([
          getDashboard(),
          getDaily(),
          getWeekly(),
          getMonthly(),
          getWorkspaces(),
          getRecentReviews(7)
        ]);
        
        setDashboard(dash);
        setDailySnapshot(daily.length > 0 ? daily[0] : null);
        // Reverse arrays for chronological order in charts
        setWeeklyTrend(weekly.reverse());
        setMonthlyTrend(monthly.reverse());
        setWorkspaces(ws);
        setWeeklyReviews(reviews.reverse());
      } catch (err) {
        console.error("Failed to fetch analytics", err);
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
  }, []);

  return (
    <div className="max-w-7xl mx-auto pb-12">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Analytics</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">Track your performance and behavioral trends</p>
        </div>
        
        <select className="bg-white dark:bg-[#1E293B] border border-gray-200 dark:border-[#334155] text-gray-700 dark:text-gray-300 rounded-lg px-4 py-2 text-sm font-medium shadow-sm outline-none focus:ring-2 focus:ring-primary/50 cursor-pointer">
          <option>Last 7 Days</option>
          <option>Last 30 Days</option>
          <option>Last 90 Days</option>
        </select>
      </div>


      <div className="mb-8">
        <InsightsCard />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        <ProductivityCard 
          score={dashboard?.productivity_score || 0} 
          delta={dailySnapshot?.productivity_delta || 0}
          loading={loading}
        />
        <EfficiencyCard
          title="Task Efficiency"
          efficiency={dashboard?.task_efficiency || 0}
          completed={dailySnapshot?.completed_tasks || 0}
          missed={dailySnapshot?.missed_tasks || 0}
          colorClass="text-emerald-500"
          loading={loading}
        />
        <EfficiencyCard
          title="Habit Efficiency"
          efficiency={dashboard?.habit_efficiency || 0}
          completed={dailySnapshot?.completed_habits || 0}
          missed={dailySnapshot?.missed_habits || 0}
          colorClass="text-amber-500"
          loading={loading}
        />
        <StreakCard 
          current={dashboard?.current_streak || 0} 
          longest={dailySnapshot?.longest_streak || 0}
          loading={loading}
        />
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        <div className="lg:col-span-2">
          <TrendChart 
            title="Weekly Productivity" 
            labels={weeklyTrend.map(s => s.date)}
            data={weeklyTrend.map(s => s.productivity_score)}
            loading={loading}
          />
        </div>
        <div className="lg:col-span-1">
          <EfficiencyChart 
            taskEff={dashboard?.task_efficiency || 0}
            habitEff={dashboard?.habit_efficiency || 0}
            loading={loading}
          />
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1 flex flex-col gap-6">
          <WorkspaceChart 
            workspaces={workspaces}
            loading={loading}
          />
          <WorkspaceLeaderboard 
            workspaces={workspaces}
            loading={loading}
          />
        </div>
        <div className="lg:col-span-2 h-full">
          {/* We reuse TrendChart for Monthly, but wrapper can control height */}
          <div className="h-full">
            <TrendChart 
              title="Monthly Trend" 
              labels={monthlyTrend.map(s => s.date)}
              data={monthlyTrend.map(s => s.productivity_score)}
              loading={loading}
            />
          </div>
        </div>
      </div>
      {/* Charts Row 3: Correlations */}
      <div className="mt-6 mb-6">
        <CorrelationChart 
          snapshots={weeklyTrend}
          reviews={weeklyReviews}
          loading={loading}
        />
      </div>
    </div>
  );
}

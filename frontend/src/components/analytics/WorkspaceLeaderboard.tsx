import { Trophy } from "lucide-react";
import { WorkspaceSnapshot } from "../../api/analytics";

interface Props {
  workspaces: WorkspaceSnapshot[];
  loading?: boolean;
}

export default function WorkspaceLeaderboard({ workspaces, loading }: Props) {
  if (loading) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm animate-pulse h-80">
        <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-6"></div>
        <div className="space-y-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-12 bg-gray-100 dark:bg-gray-800 rounded"></div>
          ))}
        </div>
      </div>
    );
  }

  // Deduplicate by workspace_id, keeping the latest (most recent date)
  // Assuming the API returns them ordered by date desc
  const uniqueWorkspaces = new Map<number, WorkspaceSnapshot>();
  workspaces.forEach((ws) => {
    if (!uniqueWorkspaces.has(ws.workspace_id)) {
      uniqueWorkspaces.set(ws.workspace_id, ws);
    }
  });

  const sorted = Array.from(uniqueWorkspaces.values()).sort((a, b) => b.overall_score - a.overall_score);

  if (sorted.length === 0) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm h-80 flex flex-col items-center justify-center text-gray-500">
        <p>No workspace data available</p>
      </div>
    );
  }

  const getRankDisplay = (index: number) => {
    switch (index) {
      case 0: return <span className="text-2xl" title="1st Place">🥇</span>;
      case 1: return <span className="text-2xl" title="2nd Place">🥈</span>;
      case 2: return <span className="text-2xl" title="3rd Place">🥉</span>;
      default: return <span className="text-lg font-bold text-gray-400 w-8 text-center">{index + 1}.</span>;
    }
  };

  return (
    <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm h-80 overflow-y-auto">
      <div className="flex items-center gap-2 mb-6">
        <Trophy className="w-5 h-5 text-amber-500" />
        <h3 className="text-gray-900 dark:text-white font-semibold">Workspace Leaderboard</h3>
      </div>
      
      <div className="space-y-3">
        {sorted.map((ws, index) => (
          <div 
            key={ws.workspace_id}
            className="flex items-center justify-between p-3 rounded-xl bg-gray-50 dark:bg-[#0F172A] border border-gray-100 dark:border-gray-800 hover:border-primary/30 transition-colors"
          >
            <div className="flex items-center gap-3">
              <div className="flex items-center justify-center w-8">
                {getRankDisplay(index)}
              </div>
              <span className="font-medium text-gray-800 dark:text-gray-200">{ws.workspace_name}</span>
            </div>
            <div className="flex items-center gap-4">
              <div className="text-right">
                <div className="text-sm text-gray-500 dark:text-gray-400">Score</div>
                <div className="font-bold text-gray-900 dark:text-white">{ws.overall_score.toFixed(1)}%</div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

import { Doughnut } from "react-chartjs-2";
import { WorkspaceSnapshot } from "../../api/analytics";

interface Props {
  workspaces: WorkspaceSnapshot[];
  loading?: boolean;
}

export default function WorkspaceChart({ workspaces, loading }: Props) {
  if (loading) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm animate-pulse h-80">
        <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4"></div>
        <div className="w-48 h-48 rounded-full border-8 border-gray-200 dark:border-gray-700 mx-auto mt-4"></div>
      </div>
    );
  }

  // Deduplicate workspaces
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

  const labels = sorted.map(ws => ws.workspace_name);
  const dataPoints = sorted.map(ws => ws.overall_score);

  // Modern colors matching the user's recommendation
  const backgroundColors = [
    "rgb(59, 130, 246)",  // blue-500 (Study)
    "rgb(34, 197, 94)",   // green-500 (Fitness)
    "rgb(139, 92, 246)",  // violet-500 (Projects)
    "rgb(6, 182, 212)",   // cyan-500 (Personal)
    "rgb(236, 72, 153)",  // pink-500 (Fallback)
  ];

  const data = {
    labels,
    datasets: [
      {
        data: dataPoints,
        backgroundColor: backgroundColors.slice(0, labels.length),
        borderColor: "rgba(0,0,0,0)",
        borderWidth: 2,
        hoverOffset: 4,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    cutout: "75%",
    plugins: {
      legend: {
        position: "right" as const,
        labels: {
          color: "#9CA3AF",
          padding: 15,
          usePointStyle: true,
          font: {
            family: "'Inter', sans-serif",
            size: 12
          }
        }
      },
      tooltip: {
        backgroundColor: "rgba(15, 23, 42, 0.9)",
        titleColor: "#fff",
        bodyColor: "#fff",
        padding: 12,
        cornerRadius: 8,
        callbacks: {
          label: function(context: any) {
            return ` ${context.label}: ${context.raw.toFixed(1)}%`;
          }
        }
      }
    }
  };

  return (
    <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm h-80 flex flex-col">
      <h3 className="text-gray-900 dark:text-white font-semibold mb-2">Workspace Breakdown</h3>
      <div className="flex-1 relative mt-2">
        <Doughnut data={data} options={options} />
      </div>
    </div>
  );
}

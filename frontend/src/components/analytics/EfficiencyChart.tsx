import { Doughnut } from "react-chartjs-2";
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend
} from "chart.js";

ChartJS.register(ArcElement, Tooltip, Legend);

interface Props {
  taskEff: number;
  habitEff: number;
  loading?: boolean;
}

export default function EfficiencyChart({ taskEff, habitEff, loading }: Props) {
  if (loading) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm animate-pulse h-80">
        <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4"></div>
        <div className="w-48 h-48 rounded-full border-8 border-gray-200 dark:border-gray-700 mx-auto mt-4"></div>
      </div>
    );
  }

  const data = {
    labels: ["Task Efficiency", "Habit Efficiency"],
    datasets: [
      {
        data: [taskEff, habitEff],
        backgroundColor: [
          "rgb(16, 185, 129)", // emerald-500
          "rgb(245, 158, 11)"  // amber-500
        ],
        borderColor: "rgba(0, 0, 0, 0)", // Invisible borders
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
        position: "bottom" as const,
        labels: {
          color: "#9CA3AF",
          padding: 20,
          usePointStyle: true,
          font: {
            family: "'Inter', sans-serif",
            size: 13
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
      <h3 className="text-gray-900 dark:text-white font-semibold mb-2">Efficiency Split</h3>
      <div className="flex-1 relative mt-2">
        <Doughnut data={data} options={options} />
      </div>
    </div>
  );
}

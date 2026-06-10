import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from "chart.js";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

interface Props {
  title: string;
  labels: string[];
  data: number[];
  loading?: boolean;
}

export default function TrendChart({ title, labels, data, loading }: Props) {
  if (loading) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm animate-pulse h-80">
        <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/4 mb-4"></div>
        <div className="h-full bg-gray-100 dark:bg-gray-800 rounded"></div>
      </div>
    );
  }

  if (data.length === 0) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm h-80 flex flex-col items-center justify-center text-gray-500">
        <p>No data available for {title.toLowerCase()}</p>
      </div>
    );
  }

  const chartData = {
    labels,
    datasets: [
      {
        label: "Productivity Score",
        data: data,
        borderColor: "rgb(168, 85, 247)", // Purple-500
        backgroundColor: "rgba(168, 85, 247, 0.1)",
        borderWidth: 3,
        tension: 0.4,
        fill: true,
        pointBackgroundColor: "rgb(168, 85, 247)",
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false,
      },
      tooltip: {
        mode: "index" as const,
        intersect: false,
        backgroundColor: "rgba(15, 23, 42, 0.9)", // slate-900
        titleColor: "#fff",
        bodyColor: "#fff",
        padding: 10,
        cornerRadius: 8,
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        max: 100,
        grid: {
          color: "rgba(156, 163, 175, 0.1)", // gray-400 with opacity
        },
        ticks: {
          color: "#9CA3AF", // gray-400
        }
      },
      x: {
        grid: {
          display: false,
        },
        ticks: {
          color: "#9CA3AF",
        }
      },
    },
  };

  return (
    <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm h-80 flex flex-col">
      <h3 className="text-gray-900 dark:text-white font-semibold mb-4">{title}</h3>
      <div className="flex-1 relative">
        <Line data={chartData} options={options} />
      </div>
    </div>
  );
}

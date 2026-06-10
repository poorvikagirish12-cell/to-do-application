import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from "chart.js";
import { AnalyticsSnapshot } from "../../api/analytics";
import { DailyReviewData } from "../../api/reviews";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

interface Props {
  snapshots: AnalyticsSnapshot[];
  reviews: DailyReviewData[];
  loading?: boolean;
}

export default function CorrelationChart({ snapshots, reviews, loading }: Props) {
  if (loading) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm animate-pulse h-96">
        <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/4 mb-4"></div>
        <div className="h-full bg-gray-100 dark:bg-gray-800 rounded"></div>
      </div>
    );
  }

  // Create a map of date -> review
  const reviewMap = new Map<string, DailyReviewData>();
  reviews.forEach(r => reviewMap.set(r.date, r));

  const labels = snapshots.map(s => s.date);
  
  // Objective Score (0-100)
  const objectiveScores = snapshots.map(s => s.productivity_score);
  
  // Subjective Rating (1-10 -> scale to 0-100 for easy overlapping, or use a dual axis)
  // We'll use a dual y-axis for better accuracy instead of manipulating the data.
  const subjectiveRatings = snapshots.map(s => reviewMap.get(s.date)?.productivity_rating || null);
  
  // Mood (1-5)
  const moods = snapshots.map(s => reviewMap.get(s.date)?.mood || null);

  const data = {
    labels,
    datasets: [
      {
        label: "Tracked Productivity (%)",
        data: objectiveScores,
        borderColor: "rgb(168, 85, 247)", // Purple-500
        backgroundColor: "rgba(168, 85, 247, 0.1)",
        borderWidth: 3,
        tension: 0.4,
        yAxisID: "y-percentage",
      },
      {
        label: "Perceived Productivity (1-10)",
        data: subjectiveRatings,
        borderColor: "rgb(59, 130, 246)", // Blue-500
        borderWidth: 2,
        borderDash: [5, 5],
        tension: 0.4,
        spanGaps: true,
        yAxisID: "y-ten",
      },
      {
        label: "Mood (1-5)",
        data: moods,
        borderColor: "rgb(245, 158, 11)", // Amber-500
        borderWidth: 2,
        borderDash: [2, 2],
        tension: 0.4,
        spanGaps: true,
        yAxisID: "y-five",
      }
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: "index" as const,
      intersect: false,
    },
    plugins: {
      legend: {
        position: "top" as const,
        labels: {
          color: "#9CA3AF",
          usePointStyle: true,
        }
      },
      tooltip: {
        backgroundColor: "rgba(15, 23, 42, 0.9)",
        titleColor: "#fff",
        bodyColor: "#fff",
        padding: 12,
        cornerRadius: 8,
      },
    },
    scales: {
      "y-percentage": {
        type: "linear" as const,
        display: true,
        position: "left" as const,
        beginAtZero: true,
        max: 100,
        title: {
          display: true,
          text: "Score %",
          color: "#9CA3AF"
        },
        grid: {
          color: "rgba(156, 163, 175, 0.1)",
        },
        ticks: { color: "#9CA3AF" }
      },
      "y-ten": {
        type: "linear" as const,
        display: true,
        position: "right" as const,
        beginAtZero: true,
        max: 10,
        title: {
          display: true,
          text: "Rating /10",
          color: "#9CA3AF"
        },
        grid: {
          drawOnChartArea: false, // only draw grid lines for the first axis
        },
        ticks: { color: "#9CA3AF" }
      },
      "y-five": {
        type: "linear" as const,
        display: false, // hide this axis to avoid clutter, it just scales the data properly
        beginAtZero: true,
        max: 5,
      },
      x: {
        grid: {
          display: false,
        },
        ticks: { color: "#9CA3AF" }
      },
    },
  };

  return (
    <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm h-96 flex flex-col">
      <h3 className="text-gray-900 dark:text-white font-semibold mb-4">Correlation: Objective vs Subjective</h3>
      <div className="flex-1 relative">
        <Line data={data} options={options} />
      </div>
    </div>
  );
}

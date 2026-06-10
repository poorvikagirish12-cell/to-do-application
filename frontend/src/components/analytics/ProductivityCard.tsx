import { TrendingUp, TrendingDown, Minus } from "lucide-react";

interface Props {
  score: number;
  delta: number;
  loading?: boolean;
}

export default function ProductivityCard({ score, delta, loading }: Props) {
  if (loading) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm animate-pulse h-40">
        <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4"></div>
        <div className="h-10 bg-gray-200 dark:bg-gray-700 rounded w-1/2 mb-2"></div>
        <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/4"></div>
      </div>
    );
  }

  const getScoreColor = (s: number) => {
    if (s >= 90) return "text-emerald-500";
    if (s >= 75) return "text-blue-500";
    if (s >= 60) return "text-amber-500";
    return "text-rose-500";
  };

  const scoreColor = getScoreColor(score);
  
  return (
    <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm flex flex-col justify-between">
      <h3 className="text-gray-500 dark:text-gray-400 font-medium mb-2">Today's Productivity</h3>
      <div className="flex items-baseline gap-2">
        <span className={`text-5xl font-bold ${scoreColor}`}>
          {score.toFixed(1)}%
        </span>
      </div>
      
      <div className="mt-4 flex items-center gap-2">
        {delta > 0 ? (
          <div className="flex items-center text-emerald-500 text-sm font-medium">
            <TrendingUp className="w-4 h-4 mr-1" />
            +{delta.toFixed(1)}% from yesterday
          </div>
        ) : delta < 0 ? (
          <div className="flex items-center text-rose-500 text-sm font-medium">
            <TrendingDown className="w-4 h-4 mr-1" />
            {delta.toFixed(1)}% from yesterday
          </div>
        ) : (
          <div className="flex items-center text-gray-500 text-sm font-medium">
            <Minus className="w-4 h-4 mr-1" />
            No change from yesterday
          </div>
        )}
      </div>
    </div>
  );
}

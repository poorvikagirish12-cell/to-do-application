import { useState, useEffect } from "react";
import { Sparkles, TrendingUp, TrendingDown, Info } from "lucide-react";
import { getInsights, Insight } from "../../api/analytics";

interface Props {
  limit?: number;
}

export default function InsightsCard({ limit }: Props) {
  const [insights, setInsights] = useState<Insight[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getInsights()
      .then(data => {
        setInsights(data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to load insights", err);
        setLoading(false);
      });
  }, []);

  const displayInsights = limit ? insights.slice(0, limit) : insights;

  if (loading) {
    return (
      <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 animate-pulse h-48">
        <div className="h-6 bg-gray-200 dark:bg-gray-700 w-1/3 rounded mb-4"></div>
        <div className="space-y-3">
          <div className="h-4 bg-gray-200 dark:bg-gray-700 w-full rounded"></div>
          <div className="h-4 bg-gray-200 dark:bg-gray-700 w-5/6 rounded"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-br from-indigo-50 to-purple-50 dark:from-[#1E293B] dark:to-[#1e1b4b] p-6 rounded-2xl shadow-sm border border-indigo-100 dark:border-indigo-900/50">
      <div className="flex items-center gap-2 mb-6">
        <Sparkles className="text-indigo-600 dark:text-indigo-400" size={24} />
        <h2 className="text-xl font-bold text-indigo-950 dark:text-indigo-100">AI Insights</h2>
      </div>

      <div className="space-y-4">
        {displayInsights.length === 0 ? (
          <p className="text-sm text-indigo-600/70 dark:text-indigo-300/70">Not enough data to generate insights yet.</p>
        ) : (
          displayInsights.map((insight, idx) => {
            const isPositive = insight.type === "positive";
            const isNegative = insight.type === "negative";
            
            return (
              <div key={idx} className="flex items-start gap-3 bg-white/60 dark:bg-[#0F172A]/60 p-4 rounded-xl backdrop-blur-sm border border-white/20 dark:border-white/5">
                <div className="mt-0.5">
                  {isPositive && <TrendingUp className="text-emerald-500" size={18} />}
                  {isNegative && <TrendingDown className="text-rose-500" size={18} />}
                  {!isPositive && !isNegative && <Info className="text-indigo-500" size={18} />}
                </div>
                <p className={`text-sm font-medium ${
                  isPositive ? "text-emerald-800 dark:text-emerald-200" :
                  isNegative ? "text-rose-800 dark:text-rose-200" :
                  "text-indigo-800 dark:text-indigo-200"
                }`}>
                  {insight.text}
                </p>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

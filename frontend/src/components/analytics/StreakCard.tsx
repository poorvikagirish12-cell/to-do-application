import { Flame } from "lucide-react";

interface Props {
  current: number;
  longest: number;
  loading?: boolean;
}

export default function StreakCard({ current, longest, loading }: Props) {
  if (loading) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm animate-pulse h-40">
        <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/2 mb-4"></div>
        <div className="h-10 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-2"></div>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm relative overflow-hidden">
      <div className="absolute -right-4 -top-4 opacity-10">
        <Flame className="w-32 h-32 text-amber-500" />
      </div>
      
      <h3 className="text-gray-500 dark:text-gray-400 font-medium mb-2 flex items-center gap-2">
        <Flame className="w-5 h-5 text-amber-500" />
        Current Streak
      </h3>
      
      <div className="flex items-baseline gap-2">
        <span className="text-4xl font-bold text-gray-900 dark:text-white">
          {current}
        </span>
        <span className="text-gray-500 dark:text-gray-400">Days</span>
      </div>
      
      <div className="mt-4 text-sm text-gray-500 dark:text-gray-400">
        Longest streak: <span className="font-semibold text-gray-700 dark:text-gray-300">{longest} days</span>
      </div>
    </div>
  );
}

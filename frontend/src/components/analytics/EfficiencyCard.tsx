import { CheckCircle2, XCircle } from "lucide-react";

interface Props {
  title: string;
  efficiency: number;
  completed: number;
  missed: number;
  colorClass: string;
  loading?: boolean;
}

export default function EfficiencyCard({ title, efficiency, completed, missed, colorClass, loading }: Props) {
  if (loading) {
    return (
      <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm animate-pulse h-40">
        <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/2 mb-4"></div>
        <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4"></div>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-[#1E293B] rounded-2xl p-6 border border-gray-200 dark:border-[#334155] shadow-sm flex flex-col justify-between">
      <h3 className="text-gray-500 dark:text-gray-400 font-medium mb-2">{title}</h3>
      <div className="flex items-baseline gap-2">
        <span className={`text-4xl font-bold ${colorClass}`}>
          {efficiency.toFixed(1)}%
        </span>
      </div>
      
      <div className="mt-4 flex items-center gap-4">
        <div className="flex items-center text-sm text-gray-600 dark:text-gray-300">
          <CheckCircle2 className="w-4 h-4 mr-1 text-emerald-500" />
          <span className="font-medium">{completed}</span>
        </div>
        <div className="flex items-center text-sm text-gray-600 dark:text-gray-300">
          <XCircle className="w-4 h-4 mr-1 text-rose-500" />
          <span className="font-medium">{missed}</span>
        </div>
      </div>
    </div>
  );
}

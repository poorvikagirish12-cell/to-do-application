import { useState, useEffect, useRef } from "react";
import { Play, Pause, Square, Timer, BarChart3, Clock } from "lucide-react";
import { startFocusSession, updateFocusSession, getFocusAnalytics, FocusAnalytics, FocusSession } from "../api/focus";
import { Line, Doughnut, Bar } from "react-chartjs-2";

export default function FocusPage() {
  const [activeTab, setActiveTab] = useState<"timer" | "analytics">("timer");
  
  // Timer State
  const [plannedMinutes, setPlannedMinutes] = useState(25);
  const [timeLeft, setTimeLeft] = useState(25 * 60);
  const [isRunning, setIsRunning] = useState(false);
  const [session, setSession] = useState<FocusSession | null>(null);
  
  const timerRef = useRef<number | null>(null);

  // Analytics State
  const [analytics, setAnalytics] = useState<FocusAnalytics | null>(null);
  const [loadingAnalytics, setLoadingAnalytics] = useState(false);

  // Handle ticking
  useEffect(() => {
    if (isRunning && timeLeft > 0) {
      timerRef.current = window.setInterval(() => {
        setTimeLeft(prev => prev - 1);
      }, 1000);
    } else if (timeLeft === 0 && isRunning) {
      // Auto-complete
      handleStop("completed");
    }
    
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [isRunning, timeLeft]);

  // Cleanup on unmount if running
  useEffect(() => {
    return () => {
      if (isRunning && session) {
        // Technically should save if user navigates away, but for now we rely on explicit stop
      }
    };
  }, [isRunning, session]);

  const loadAnalytics = async () => {
    try {
      setLoadingAnalytics(true);
      const data = await getFocusAnalytics();
      setAnalytics(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingAnalytics(false);
    }
  };

  useEffect(() => {
    if (activeTab === "analytics") {
      loadAnalytics();
    }
  }, [activeTab]);

  const setPreset = (mins: number) => {
    if (isRunning) return;
    setPlannedMinutes(mins);
    setTimeLeft(mins * 60);
  };

  const handleStart = async () => {
    if (!session) {
      try {
        const newSession = await startFocusSession(plannedMinutes);
        setSession(newSession);
      } catch (err) {
        console.error("Failed to start session", err);
        return;
      }
    }
    setIsRunning(true);
  };

  const handlePause = () => {
    setIsRunning(false);
  };

  const handleStop = async (status: "completed" | "cancelled" = "cancelled") => {
    setIsRunning(false);
    if (timerRef.current) clearInterval(timerRef.current);
    
    if (session) {
      const actualSeconds = (plannedMinutes * 60) - timeLeft;
      const actualMinutes = Math.max(1, Math.round(actualSeconds / 60)); // Minimum 1 minute recorded if stopped immediately
      
      try {
        await updateFocusSession(session.id, actualMinutes, status);
        alert(`Session ${status}! Recorded ${actualMinutes} minutes.`);
      } catch (err) {
        console.error("Failed to update session", err);
      }
    }
    
    setSession(null);
    setTimeLeft(plannedMinutes * 60); // Reset timer
  };

  const formatTime = (seconds: number) => {
    const m = Math.floor(seconds / 60).toString().padStart(2, "0");
    const s = (seconds % 60).toString().padStart(2, "0");
    return `${m}:${s}`;
  };

  // Chart configs
  const trendData = {
    labels: analytics?.trend_data.map(d => d.date) || [],
    datasets: [{
      label: "Focus Minutes",
      data: analytics?.trend_data.map(d => d.minutes) || [],
      borderColor: "rgb(236, 72, 153)", // Pink
      backgroundColor: "rgba(236, 72, 153, 0.1)",
      fill: true,
      tension: 0.4,
    }]
  };

  const distData = {
    labels: analytics?.workspace_distribution.map(d => d.name) || [],
    datasets: [{
      data: analytics?.workspace_distribution.map(d => d.minutes) || [],
      backgroundColor: ["#3b82f6", "#10b981", "#8b5cf6", "#f59e0b", "#64748b"],
      borderWidth: 0
    }]
  };

  const pvsaData = {
    labels: ["Planned vs Actual"],
    datasets: [
      {
        label: "Planned (mins)",
        data: [analytics?.planned_vs_actual.planned || 0],
        backgroundColor: "rgba(148, 163, 184, 0.5)",
        borderRadius: 4
      },
      {
        label: "Actual (mins)",
        data: [analytics?.planned_vs_actual.actual || 0],
        backgroundColor: "rgb(236, 72, 153)",
        borderRadius: 4
      }
    ]
  };

  return (
    <div className="max-w-5xl mx-auto pb-16">
      
      <header className="mb-8 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-3">
            <Timer className="text-pink-500" size={32} />
            Focus Sessions
          </h1>
          <p className="text-gray-500 dark:text-gray-400 mt-2">Deep work tracking and analytics.</p>
        </div>

        <div className="flex bg-gray-100 dark:bg-gray-800 p-1 rounded-xl w-max">
          <button
            onClick={() => setActiveTab("timer")}
            className={`px-6 py-2 rounded-lg font-medium text-sm flex items-center gap-2 transition-all ${
              activeTab === "timer" 
                ? "bg-white dark:bg-gray-700 text-gray-900 dark:text-white shadow-sm" 
                : "text-gray-500 hover:text-gray-700 dark:hover:text-gray-300"
            }`}
          >
            <Clock size={16} /> Timer
          </button>
          <button
            onClick={() => setActiveTab("analytics")}
            className={`px-6 py-2 rounded-lg font-medium text-sm flex items-center gap-2 transition-all ${
              activeTab === "analytics" 
                ? "bg-white dark:bg-gray-700 text-gray-900 dark:text-white shadow-sm" 
                : "text-gray-500 hover:text-gray-700 dark:hover:text-gray-300"
            }`}
          >
            <BarChart3 size={16} /> Analytics
          </button>
        </div>
      </header>

      {/* TIMER TAB */}
      {activeTab === "timer" && (
        <div className="flex flex-col items-center justify-center py-12">
          
          <div className="bg-white dark:bg-[#1E293B] border border-gray-100 dark:border-[#334155] rounded-[3rem] p-12 md:p-20 shadow-sm flex flex-col items-center w-full max-w-2xl">
            
            {/* Presets */}
            <div className="flex flex-wrap justify-center gap-3 mb-12">
              {[15, 25, 50, 90].map(mins => (
                <button
                  key={mins}
                  onClick={() => setPreset(mins)}
                  disabled={isRunning || session !== null}
                  className={`px-4 py-2 rounded-full font-medium transition-all ${
                    plannedMinutes === mins
                      ? "bg-pink-100 dark:bg-pink-900/30 text-pink-600 dark:text-pink-400 ring-2 ring-pink-500"
                      : "bg-gray-50 dark:bg-gray-800 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-700 disabled:opacity-50"
                  }`}
                >
                  {mins} min
                </button>
              ))}
            </div>

            {/* Timer Display */}
            <div className="relative flex items-center justify-center w-64 h-64 md:w-80 md:h-80 rounded-full bg-gray-50 dark:bg-gray-800/50 mb-12 border-[8px] border-gray-100 dark:border-gray-800 shadow-inner">
              <svg className="absolute inset-0 w-full h-full transform -rotate-90">
                <circle
                  cx="50%"
                  cy="50%"
                  r="48%"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="8"
                  className="text-gray-200 dark:text-gray-700"
                />
                <circle
                  cx="50%"
                  cy="50%"
                  r="48%"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="8"
                  strokeDasharray="301.59" // 2 * pi * 48 (approx 301)
                  strokeDashoffset={301.59 - (301.59 * (timeLeft / (plannedMinutes * 60)))}
                  className="text-pink-500 transition-all duration-1000 ease-linear"
                  strokeLinecap="round"
                />
              </svg>
              <div className="text-6xl md:text-8xl font-black text-gray-800 dark:text-white tracking-tighter z-10 font-mono">
                {formatTime(timeLeft)}
              </div>
            </div>

            {/* Controls */}
            <div className="flex items-center gap-6">
              {!isRunning ? (
                <button 
                  onClick={handleStart}
                  className="w-20 h-20 flex items-center justify-center bg-pink-500 hover:bg-pink-600 text-white rounded-full shadow-lg shadow-pink-500/30 hover:scale-105 transition-all"
                >
                  <Play size={32} className="ml-2" />
                </button>
              ) : (
                <button 
                  onClick={handlePause}
                  className="w-20 h-20 flex items-center justify-center bg-amber-500 hover:bg-amber-600 text-white rounded-full shadow-lg shadow-amber-500/30 hover:scale-105 transition-all"
                >
                  <Pause size={32} />
                </button>
              )}
              
              <button 
                onClick={() => handleStop("cancelled")}
                disabled={!session}
                className="w-16 h-16 flex items-center justify-center bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 text-gray-600 dark:text-gray-300 rounded-full transition-all disabled:opacity-50 hover:scale-105"
              >
                <Square size={24} />
              </button>
            </div>

          </div>
        </div>
      )}

      {/* ANALYTICS TAB */}
      {activeTab === "analytics" && (
        <div className="space-y-6">
          
          {loadingAnalytics ? (
             <div className="animate-pulse h-64 bg-gray-100 dark:bg-gray-800 rounded-2xl w-full"></div>
          ) : (
            <>
              {/* KPIs */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-white dark:bg-[#1E293B] p-6 rounded-2xl border border-gray-100 dark:border-[#334155]">
                  <p className="text-sm font-medium text-gray-500 mb-1">Today</p>
                  <h3 className="text-2xl font-bold dark:text-white">{analytics?.today_minutes} <span className="text-sm font-normal text-gray-400">min</span></h3>
                </div>
                <div className="bg-white dark:bg-[#1E293B] p-6 rounded-2xl border border-gray-100 dark:border-[#334155]">
                  <p className="text-sm font-medium text-gray-500 mb-1">This Week</p>
                  <h3 className="text-2xl font-bold dark:text-white">{analytics?.weekly_minutes} <span className="text-sm font-normal text-gray-400">min</span></h3>
                </div>
                <div className="bg-white dark:bg-[#1E293B] p-6 rounded-2xl border border-gray-100 dark:border-[#334155]">
                  <p className="text-sm font-medium text-gray-500 mb-1">Avg Session</p>
                  <h3 className="text-2xl font-bold dark:text-white">{analytics?.avg_session_length} <span className="text-sm font-normal text-gray-400">min</span></h3>
                </div>
                <div className="bg-white dark:bg-[#1E293B] p-6 rounded-2xl border border-gray-100 dark:border-[#334155]">
                  <p className="text-sm font-medium text-gray-500 mb-1">Longest</p>
                  <h3 className="text-2xl font-bold text-pink-500">{analytics?.longest_session} <span className="text-sm font-normal text-pink-400">min</span></h3>
                </div>
              </div>

              {/* Charts */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                <div className="lg:col-span-2 bg-white dark:bg-[#1E293B] p-6 rounded-2xl border border-gray-100 dark:border-[#334155] h-80 flex flex-col">
                  <h3 className="font-bold text-gray-800 dark:text-gray-200 mb-4">Focus Trend (7 Days)</h3>
                  <div className="flex-1 relative">
                    <Line 
                      data={trendData} 
                      options={{
                        responsive: true, maintainAspectRatio: false,
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true } }
                      }} 
                    />
                  </div>
                </div>

                <div className="bg-white dark:bg-[#1E293B] p-6 rounded-2xl border border-gray-100 dark:border-[#334155] h-80 flex flex-col">
                  <h3 className="font-bold text-gray-800 dark:text-gray-200 mb-4">Distribution</h3>
                  <div className="flex-1 relative flex justify-center pb-4">
                    <Doughnut 
                      data={distData} 
                      options={{
                        responsive: true, maintainAspectRatio: false,
                        plugins: { legend: { position: 'bottom' } },
                        cutout: "70%"
                      }} 
                    />
                  </div>
                </div>

                <div className="lg:col-span-3 bg-white dark:bg-[#1E293B] p-6 rounded-2xl border border-gray-100 dark:border-[#334155] h-80 flex flex-col">
                  <h3 className="font-bold text-gray-800 dark:text-gray-200 mb-4">Execution: Planned vs Actual</h3>
                  <div className="flex-1 relative">
                    <Bar 
                      data={pvsaData} 
                      options={{
                        responsive: true, maintainAspectRatio: false,
                        indexAxis: 'y',
                        plugins: { legend: { position: 'bottom' } },
                        scales: { x: { beginAtZero: true } }
                      }} 
                    />
                  </div>
                </div>

              </div>
            </>
          )}

        </div>
      )}

    </div>
  );
}

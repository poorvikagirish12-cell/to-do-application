import { NavLink } from "react-router-dom";
import { LayoutDashboard, CheckSquare, Activity, Settings, Target, Zap, BarChart2, BookOpen, DownloadCloud, Timer } from "lucide-react";
import { useState, useEffect } from "react";

export default function Sidebar() {
  const [darkMode, setDarkMode] = useState(true);

  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [darkMode]);

  const navItems = [
    { name: "Dashboard", path: "/", icon: LayoutDashboard },
    { name: "Focus", path: "/focus", icon: Timer },
    { name: "Analytics", path: "/analytics", icon: BarChart2 },
    { name: "Daily Review", path: "/review", icon: BookOpen },
    { name: "Reports", path: "/reports", icon: DownloadCloud },
    { name: "Tasks", path: "/tasks", icon: CheckSquare },
    { name: "Habits", path: "/habits", icon: Activity },
    { name: "Trackers", path: "/trackers", icon: Target },
    { name: "Settings", path: "/settings", icon: Settings },
  ];

  return (
    <div className="w-64 h-full bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 flex flex-col transition-colors duration-200 shadow-sm z-10">
      <div className="p-6 flex items-center gap-3">
        <div className="bg-primary/10 dark:bg-primary/20 p-2 rounded-lg">
          <Zap className="w-6 h-6 text-primary" />
        </div>
        <h1 className="text-xl font-bold text-gray-900 dark:text-white">TaskFlow AI</h1>
      </div>
      
      <nav className="flex-1 px-4 py-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 ${
                isActive 
                  ? "bg-primary text-white shadow-md shadow-primary/30" 
                  : "text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700/50 hover:text-gray-900 dark:hover:text-gray-100"
              }`
            }
          >
            <item.icon className="w-5 h-5" />
            <span className="font-medium">{item.name}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-gray-200 dark:border-gray-700">
        <button 
          onClick={() => setDarkMode(!darkMode)}
          className="w-full py-2 px-4 rounded-lg bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 font-medium hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
        >
          {darkMode ? 'Light Mode' : 'Dark Mode'}
        </button>
      </div>
    </div>
  );
}

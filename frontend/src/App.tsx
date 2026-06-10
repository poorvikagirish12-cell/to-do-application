import { BrowserRouter, Routes, Route } from "react-router-dom";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import AnalyticsPage from "./pages/AnalyticsPage";
import ReviewPage from "./pages/ReviewPage";
import ReportsPage from "./pages/ReportsPage";
import FocusPage from "./pages/FocusPage";
import SettingsPage from "./pages/SettingsPage";

function App() {
  return (
    <BrowserRouter>
      <div className="flex h-screen w-screen overflow-hidden bg-gray-50 dark:bg-gray-900 transition-colors duration-200">
        <Sidebar />
        <main className="flex-1 h-full overflow-y-auto p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/focus" element={<FocusPage />} />
            <Route path="/review" element={<ReviewPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/tasks" element={<div className="text-2xl text-gray-800 dark:text-gray-100 font-bold">Tasks</div>} />
            <Route path="/habits" element={<div className="text-2xl text-gray-800 dark:text-gray-100 font-bold">Habits</div>} />
            <Route path="/trackers" element={<div className="text-2xl text-gray-800 dark:text-gray-100 font-bold">Trackers</div>} />
            <Route path="/settings" element={<div className="text-2xl text-gray-800 dark:text-gray-100 font-bold">Settings</div>} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;

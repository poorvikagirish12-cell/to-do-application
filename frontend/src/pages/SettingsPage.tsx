import { useState, useEffect } from "react";
import { DownloadCloud, CheckCircle, AlertTriangle, Send } from "lucide-react";
import axios from "axios";

export default function SettingsPage() {
  const [backupStatus, setBackupStatus] = useState<"idle" | "loading" | "success" | "error">("idle");
  const [backupMessage, setBackupMessage] = useState("");
  
  const [telegramEnabled, setTelegramEnabled] = useState(false);
  const [telegramChatId, setTelegramChatId] = useState("");
  const [hasToken, setHasToken] = useState(false);
  
  const [testStatus, setTestStatus] = useState<"idle" | "loading" | "success" | "error">("idle");
  const [testMessage, setTestMessage] = useState("");

  useEffect(() => {
    // Fetch initial settings
    axios.get("http://127.0.0.1:8000/settings/")
      .then(res => {
        setTelegramEnabled(res.data.telegram_enabled || false);
        setTelegramChatId(res.data.telegram_chat_id || "");
        setHasToken(res.data.has_telegram_token || false);
      })
      .catch(err => console.error("Failed to load settings:", err));
  }, []);

  const saveSettings = async (updates: any) => {
    try {
      await axios.put("http://127.0.0.1:8000/settings/", updates);
    } catch (err) {
      console.error("Failed to save settings:", err);
    }
  };

  const handleBackup = async () => {
    setBackupStatus("loading");
    try {
      const res = await axios.post("http://127.0.0.1:8000/settings/backup");
      setBackupMessage(res.data.message);
      setBackupStatus("success");
    } catch (err) {
      setBackupMessage("Failed to backup database.");
      setBackupStatus("error");
    }
  };
  
  const handleTestTelegram = async () => {
    if (!telegramChatId) {
      setTestMessage("Please enter a Chat ID first.");
      setTestStatus("error");
      return;
    }
    
    setTestStatus("loading");
    try {
      const res = await axios.post("http://127.0.0.1:8000/settings/test-telegram", { chat_id: telegramChatId });
      if (res.data.success) {
        setTestMessage("✅ TaskFlow AI Telegram integration is working.");
        setTestStatus("success");
      } else {
        setTestMessage(res.data.message || "Failed to send message.");
        setTestStatus("error");
      }
    } catch (err) {
      setTestMessage("API error. Ensure backend is running.");
      setTestStatus("error");
    }
  };

  return (
    <div className="max-w-4xl mx-auto pb-16 space-y-8">
      <header>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Settings</h1>
        <p className="text-gray-500 dark:text-gray-400 mt-2">Manage your app preferences and data.</p>
      </header>

      {/* Telegram Notifications */}
      <section className="bg-white dark:bg-[#1E293B] p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-[#334155]">
        <h2 className="text-xl font-bold text-gray-800 dark:text-gray-200 mb-4 flex items-center gap-2">
          <Send className="text-blue-500" />
          Telegram Integration
        </h2>
        
        <div className="space-y-6">
          <label className="flex items-center gap-3 cursor-pointer">
            <input 
              type="checkbox"
              checked={telegramEnabled}
              onChange={(e) => {
                setTelegramEnabled(e.target.checked);
                saveSettings({ telegram_enabled: e.target.checked });
              }}
              className="w-5 h-5 rounded border-gray-300 text-primary focus:ring-primary"
            />
            <span className="text-gray-700 dark:text-gray-300 font-medium">Enable Telegram Notifications</span>
          </label>
          
          <div className="max-w-md">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Chat ID
            </label>
            <input 
              type="text"
              value={telegramChatId}
              onChange={(e) => setTelegramChatId(e.target.value)}
              onBlur={() => saveSettings({ telegram_chat_id: telegramChatId })}
              placeholder="e.g. 123456789"
              className="w-full bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 text-gray-900 dark:text-white rounded-lg px-4 py-2 focus:ring-2 focus:ring-primary outline-none"
            />
          </div>
          
          <div>
            <span className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Bot Token Status:</span>
            {hasToken ? (
              <span className="text-sm text-emerald-600 dark:text-emerald-400 flex items-center gap-1"><CheckCircle size={14}/> Loaded from .env</span>
            ) : (
              <span className="text-sm text-rose-600 dark:text-rose-400 flex items-center gap-1"><AlertTriangle size={14}/> Missing in .env</span>
            )}
          </div>
          
          <div className="pt-2">
            <button 
              onClick={handleTestTelegram}
              disabled={testStatus === "loading"}
              className="bg-gray-100 hover:bg-gray-200 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-800 dark:text-gray-200 font-medium py-2 px-6 rounded-lg transition-colors flex items-center gap-2 disabled:opacity-50 border border-gray-300 dark:border-gray-600"
            >
              <Send size={18} />
              {testStatus === "loading" ? "Testing..." : "Test Telegram"}
            </button>
            
            {testStatus === "success" && (
              <p className="mt-3 text-sm text-emerald-600 dark:text-emerald-400">{testMessage}</p>
            )}
            
            {testStatus === "error" && (
              <p className="mt-3 text-sm text-rose-600 dark:text-rose-400">{testMessage}</p>
            )}
          </div>
        </div>
      </section>

      {/* Backup */}
      <section className="bg-white dark:bg-[#1E293B] p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-[#334155]">
        <h2 className="text-xl font-bold text-gray-800 dark:text-gray-200 mb-4 flex items-center gap-2">
          <DownloadCloud className="text-indigo-500" />
          Data Backup
        </h2>
        <p className="text-gray-600 dark:text-gray-400 mb-6">
          TaskFlow AI securely stores your data locally on this device. You can create a snapshot backup of your entire database at any time. 
          Backups are saved to your Documents folder.
        </p>

        <button 
          onClick={handleBackup}
          disabled={backupStatus === "loading"}
          className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-6 rounded-lg transition-colors flex items-center gap-2 disabled:opacity-50"
        >
          <DownloadCloud size={18} />
          {backupStatus === "loading" ? "Backing up..." : "Backup Now"}
        </button>

        {backupStatus === "success" && (
          <div className="mt-4 flex items-center gap-2 text-emerald-600 dark:text-emerald-400">
            <CheckCircle size={16} />
            <span className="text-sm">{backupMessage}</span>
          </div>
        )}

        {backupStatus === "error" && (
          <div className="mt-4 flex items-center gap-2 text-rose-600 dark:text-rose-400">
            <AlertTriangle size={16} />
            <span className="text-sm">{backupMessage}</span>
          </div>
        )}
      </section>
    </div>
  );
}

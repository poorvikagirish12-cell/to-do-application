import { FileText, Download, FileSpreadsheet, FileBox } from "lucide-react";

export default function ReportsPage() {
  const handleExportCSV = (entity: string) => {
    window.open(`http://localhost:8000/exports/csv/${entity}`, "_blank");
  };

  const handleExportPDF = (period: string) => {
    window.open(`http://localhost:8000/exports/pdf/${period}`, "_blank");
  };

  return (
    <div className="max-w-5xl mx-auto pb-16">
      <header className="mb-10">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Reports & Exports</h1>
        <p className="text-gray-500 dark:text-gray-400 mt-2">Download raw data or generate professional PDF summaries.</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        
        {/* PDF Reports Section */}
        <section>
          <div className="flex items-center gap-3 mb-6">
            <div className="p-3 bg-red-100 dark:bg-red-900/30 text-red-600 dark:text-red-400 rounded-xl">
              <FileText size={24} />
            </div>
            <h2 className="text-2xl font-bold text-gray-800 dark:text-gray-200">PDF Reports</h2>
          </div>
          
          <div className="space-y-4">
            <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 hover:border-red-300 dark:hover:border-red-700 transition-colors">
              <div className="flex justify-between items-center mb-4">
                <div>
                  <h3 className="font-bold text-lg text-gray-900 dark:text-gray-100">Daily Summary</h3>
                  <p className="text-sm text-gray-500 dark:text-gray-400">Today's score, task completions, and reflections.</p>
                </div>
                <button 
                  onClick={() => handleExportPDF("daily")}
                  className="flex items-center gap-2 px-4 py-2 bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 font-medium rounded-lg hover:bg-red-100 dark:hover:bg-red-900/40 transition-colors"
                >
                  <Download size={18} /> Generate
                </button>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 hover:border-red-300 dark:hover:border-red-700 transition-colors">
              <div className="flex justify-between items-center mb-4">
                <div>
                  <h3 className="font-bold text-lg text-gray-900 dark:text-gray-100">Weekly Report</h3>
                  <p className="text-sm text-gray-500 dark:text-gray-400">Last 7 days of metrics, best/worst days, and workspace rankings.</p>
                </div>
                <button 
                  onClick={() => handleExportPDF("weekly")}
                  className="flex items-center gap-2 px-4 py-2 bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 font-medium rounded-lg hover:bg-red-100 dark:hover:bg-red-900/40 transition-colors"
                >
                  <Download size={18} /> Generate
                </button>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 hover:border-red-300 dark:hover:border-red-700 transition-colors">
              <div className="flex justify-between items-center mb-4">
                <div>
                  <h3 className="font-bold text-lg text-gray-900 dark:text-gray-100">Monthly Report</h3>
                  <p className="text-sm text-gray-500 dark:text-gray-400">30-day aggregate trends and performance stats.</p>
                </div>
                <button 
                  onClick={() => handleExportPDF("monthly")}
                  className="flex items-center gap-2 px-4 py-2 bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 font-medium rounded-lg hover:bg-red-100 dark:hover:bg-red-900/40 transition-colors"
                >
                  <Download size={18} /> Generate
                </button>
              </div>
            </div>
          </div>
        </section>

        {/* CSV Data Dumps Section */}
        <section>
          <div className="flex items-center gap-3 mb-6">
            <div className="p-3 bg-emerald-100 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 rounded-xl">
              <FileSpreadsheet size={24} />
            </div>
            <h2 className="text-2xl font-bold text-gray-800 dark:text-gray-200">CSV Data Dumps</h2>
          </div>
          
          <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-6">
              Download your raw database tables for personal analysis in Excel or Google Sheets.
            </p>
            
            <div className="grid grid-cols-2 gap-4">
              <button 
                onClick={() => handleExportCSV("tasks")}
                className="flex flex-col items-center justify-center p-6 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-700 hover:border-emerald-400 dark:hover:border-emerald-500 hover:shadow-md transition-all group"
              >
                <FileBox className="text-gray-400 group-hover:text-emerald-500 mb-2" size={32} />
                <span className="font-medium text-gray-700 dark:text-gray-300">Tasks.csv</span>
              </button>

              <button 
                onClick={() => handleExportCSV("habits")}
                className="flex flex-col items-center justify-center p-6 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-700 hover:border-emerald-400 dark:hover:border-emerald-500 hover:shadow-md transition-all group"
              >
                <FileBox className="text-gray-400 group-hover:text-emerald-500 mb-2" size={32} />
                <span className="font-medium text-gray-700 dark:text-gray-300">Habits.csv</span>
              </button>

              <button 
                onClick={() => handleExportCSV("reviews")}
                className="flex flex-col items-center justify-center p-6 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-700 hover:border-emerald-400 dark:hover:border-emerald-500 hover:shadow-md transition-all group"
              >
                <FileBox className="text-gray-400 group-hover:text-emerald-500 mb-2" size={32} />
                <span className="font-medium text-gray-700 dark:text-gray-300">Reviews.csv</span>
              </button>

              <button 
                onClick={() => handleExportCSV("analytics")}
                className="flex flex-col items-center justify-center p-6 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-700 hover:border-emerald-400 dark:hover:border-emerald-500 hover:shadow-md transition-all group"
              >
                <FileBox className="text-gray-400 group-hover:text-emerald-500 mb-2" size={32} />
                <span className="font-medium text-gray-700 dark:text-gray-300">Analytics.csv</span>
              </button>
            </div>
          </div>
        </section>
        
      </div>
    </div>
  );
}

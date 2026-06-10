import { useState, useEffect } from "react";
import { Smile, Frown, Meh, Battery, BatteryFull, BatteryLow, Zap, Activity } from "lucide-react";
import { DailyReviewData, getReview, updateReview } from "../api/reviews";

export default function ReviewPage() {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [_, setReview] = useState<DailyReviewData | null>(null);
  
  // Form State
  const [mood, setMood] = useState<number | null>(null);
  const [energy, setEnergy] = useState<number | null>(null);
  const [stress, setStress] = useState<number | null>(null);
  const [productivity, setProductivity] = useState<number | null>(null);
  const [notes, setNotes] = useState("");

  const todayStr = new Date().toISOString().split('T')[0];

  useEffect(() => {
    const fetchReview = async () => {
      try {
        setLoading(true);
        const data = await getReview(todayStr);
        setReview(data);
        
        // Populate form if data exists
        if (data.mood) setMood(data.mood);
        if (data.energy_level) setEnergy(data.energy_level);
        if (data.stress_level) setStress(data.stress_level);
        if (data.productivity_rating) setProductivity(data.productivity_rating);
        if (data.notes) setNotes(data.notes);
        
      } catch (err) {
        console.error("Failed to load today's review", err);
      } finally {
        setLoading(false);
      }
    };
    
    fetchReview();
  }, [todayStr]);

  const handleSave = async () => {
    try {
      setSaving(true);
      const updated = await updateReview(todayStr, {
        mood: mood || undefined,
        energy_level: energy || undefined,
        stress_level: stress || undefined,
        productivity_rating: productivity || undefined,
        notes: notes || undefined
      });
      setReview(updated);
      alert("Daily review saved successfully!");
    } catch (err) {
      console.error("Failed to save review", err);
      alert("Failed to save review.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto py-12 flex justify-center">
        <div className="animate-pulse flex flex-col items-center gap-4">
          <div className="h-8 w-48 bg-gray-200 dark:bg-gray-700 rounded"></div>
          <div className="h-64 w-full bg-gray-100 dark:bg-gray-800 rounded-xl mt-8"></div>
        </div>
      </div>
    );
  }

  // Helper for rendering 1-5 icon selectors
  const renderScale = (
    currentValue: number | null, 
    setValue: (val: number) => void, 
    icons: React.ReactNode[],
    labels: string[],
    colorClass: string
  ) => {
    return (
      <div className="flex justify-between items-center w-full max-w-md mx-auto gap-2">
        {[1, 2, 3, 4, 5].map((val, idx) => (
          <button
            key={val}
            onClick={() => setValue(val)}
            className={`flex flex-col items-center justify-center p-4 rounded-xl transition-all ${
              currentValue === val 
                ? `bg-${colorClass}-100 dark:bg-${colorClass}-900/30 text-${colorClass}-600 dark:text-${colorClass}-400 ring-2 ring-${colorClass}-500 shadow-md` 
                : "bg-gray-50 dark:bg-gray-800 text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 hover:text-gray-600 dark:hover:text-gray-300"
            }`}
          >
            <div className="mb-2">{icons[idx]}</div>
            <span className="text-xs font-medium">{labels[idx]}</span>
          </button>
        ))}
      </div>
    );
  };

  return (
    <div className="max-w-4xl mx-auto pb-16 pt-8">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">Daily Reflection</h1>
        <p className="text-gray-500 dark:text-gray-400">Take a moment to review how {todayStr} went.</p>
      </div>

      <div className="space-y-12 bg-white dark:bg-[#1E293B] p-8 md:p-12 rounded-3xl shadow-sm border border-gray-100 dark:border-[#334155]">
        
        {/* Mood */}
        <section className="text-center">
          <h2 className="text-xl font-semibold text-gray-800 dark:text-gray-200 mb-6 flex items-center justify-center gap-2">
            <Smile className="text-amber-500" /> How was your mood today?
          </h2>
          {renderScale(
            mood, 
            setMood,
            [<Frown size={32}/>, <Frown size={32} opacity={0.7}/>, <Meh size={32}/>, <Smile size={32} opacity={0.7}/>, <Smile size={32}/>],
            ["Terrible", "Bad", "Okay", "Good", "Awesome"],
            "amber"
          )}
        </section>

        {/* Energy */}
        <section className="text-center">
          <h2 className="text-xl font-semibold text-gray-800 dark:text-gray-200 mb-6 flex items-center justify-center gap-2">
            <Zap className="text-emerald-500" /> What was your energy level?
          </h2>
          {renderScale(
            energy, 
            setEnergy,
            [<BatteryLow size={32}/>, <BatteryLow size={32}/>, <Battery size={32}/>, <BatteryFull size={32}/>, <BatteryFull size={32}/>],
            ["Exhausted", "Low", "Average", "High", "Energized"],
            "emerald"
          )}
        </section>

        {/* Stress */}
        <section className="text-center">
          <h2 className="text-xl font-semibold text-gray-800 dark:text-gray-200 mb-6 flex items-center justify-center gap-2">
            <Activity className="text-rose-500" /> How stressed did you feel?
          </h2>
          {renderScale(
            stress, 
            setStress,
            [<Smile size={32}/>, <Meh size={32}/>, <Frown size={32} opacity={0.5}/>, <Frown size={32}/>, <Activity size={32}/>],
            ["Relaxed", "Calm", "Tense", "Stressed", "Overwhelmed"],
            "rose"
          )}
        </section>

        {/* Productivity Rating (1-10) */}
        <section className="text-center border-t border-gray-100 dark:border-gray-800 pt-10">
          <h2 className="text-xl font-semibold text-gray-800 dark:text-gray-200 mb-2">Subjective Productivity</h2>
          <p className="text-gray-500 dark:text-gray-400 mb-6 text-sm">Regardless of the tracked tasks, how productive did you feel?</p>
          
          <div className="flex flex-wrap justify-center gap-2 max-w-2xl mx-auto">
            {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((val) => (
              <button
                key={val}
                onClick={() => setProductivity(val)}
                className={`w-12 h-12 rounded-full font-bold text-lg transition-all ${
                  productivity === val
                    ? "bg-primary text-white shadow-lg shadow-primary/30 scale-110"
                    : "bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700"
                }`}
              >
                {val}
              </button>
            ))}
          </div>
        </section>

        {/* Notes */}
        <section className="border-t border-gray-100 dark:border-gray-800 pt-10">
          <h2 className="text-xl font-semibold text-gray-800 dark:text-gray-200 mb-4">Reflections & Notes</h2>
          <textarea
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="What went well today? What could be improved tomorrow?"
            className="w-full h-40 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl p-6 text-gray-800 dark:text-gray-200 outline-none focus:ring-2 focus:ring-primary/50 resize-none"
          />
        </section>

        {/* Submit */}
        <div className="flex justify-center pt-4">
          <button
            onClick={handleSave}
            disabled={saving}
            className="px-10 py-4 bg-primary text-white font-bold rounded-2xl shadow-lg shadow-primary/30 hover:shadow-primary/50 hover:-translate-y-1 transition-all disabled:opacity-70 disabled:hover:translate-y-0"
          >
            {saving ? "Saving Reflection..." : "Save Daily Reflection"}
          </button>
        </div>
        
      </div>
    </div>
  );
}

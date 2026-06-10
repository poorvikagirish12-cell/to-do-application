from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta, datetime
from typing import List, Dict, Any

from backend.models.domain import AnalyticsSnapshot, DailyReview, FocusSession, HabitLog

def generate_insights(db: Session) -> List[Dict[str, str]]:
    insights = []
    
    today = datetime.utcnow().date()
    
    # 1. Trend Delta (Last 7 vs Prior 7)
    trend_insight = _analyze_trend_delta(db, today)
    if trend_insight:
        insights.append(trend_insight)
        
    # 2. Best Day of Week
    best_day_insight = _analyze_best_day(db, today)
    if best_day_insight:
        insights.append(best_day_insight)
        
    # 3. Mood Correlation
    mood_insight = _analyze_mood_correlation(db, today)
    if mood_insight:
        insights.append(mood_insight)
        
    # Fallback if no insights generated due to lack of data
    if not insights:
        insights.append({
            "type": "neutral",
            "text": "Keep tracking your tasks, habits, and focus sessions to generate personalized AI insights."
        })
        
    return insights

def _analyze_trend_delta(db: Session, today: date) -> Dict[str, str]:
    # Last 7 days
    last_7_start = today - timedelta(days=6)
    last_7_snaps = db.query(AnalyticsSnapshot).filter(
        AnalyticsSnapshot.date >= last_7_start,
        AnalyticsSnapshot.date <= today
    ).all()
    
    # Prior 7 days
    prior_7_start = today - timedelta(days=13)
    prior_7_end = today - timedelta(days=7)
    prior_7_snaps = db.query(AnalyticsSnapshot).filter(
        AnalyticsSnapshot.date >= prior_7_start,
        AnalyticsSnapshot.date <= prior_7_end
    ).all()
    
    if not last_7_snaps or not prior_7_snaps:
        return None
        
    last_7_avg = sum(s.productivity_score for s in last_7_snaps) / len(last_7_snaps)
    prior_7_avg = sum(s.productivity_score for s in prior_7_snaps) / len(prior_7_snaps)
    
    delta = last_7_avg - prior_7_avg
    
    if abs(delta) < 2.0:
        return {
            "type": "neutral",
            "text": "Your productivity score is stable compared to last week."
        }
    elif delta > 0:
        return {
            "type": "positive",
            "text": f"Great job! Your productivity score improved by {delta:.1f}% compared to last week."
        }
    else:
        return {
            "type": "negative",
            "text": f"Your productivity score dropped by {abs(delta):.1f}% compared to last week. Consider reviewing your workload."
        }

def _analyze_best_day(db: Session, today: date) -> Dict[str, str]:
    # Look at last 30 days
    start_date = today - timedelta(days=30)
    snaps = db.query(AnalyticsSnapshot).filter(AnalyticsSnapshot.date >= start_date).all()
    
    if len(snaps) < 7:
        return None # Not enough data
        
    day_scores = {}
    day_counts = {}
    
    for s in snaps:
        day_name = s.date.strftime("%A")
        day_scores[day_name] = day_scores.get(day_name, 0) + s.productivity_score
        day_counts[day_name] = day_counts.get(day_name, 0) + 1
        
    best_day = None
    best_avg = 0
    
    for day, total in day_scores.items():
        avg = total / day_counts[day]
        if avg > best_avg:
            best_avg = avg
            best_day = day
            
    if best_day and best_avg > 50:
        return {
            "type": "positive",
            "text": f"{best_day} is consistently your highest-performing day (Avg: {best_avg:.1f}%)."
        }
    return None

def _analyze_mood_correlation(db: Session, today: date) -> Dict[str, str]:
    # Need to join DailyReview and AnalyticsSnapshot
    start_date = today - timedelta(days=30)
    
    reviews = db.query(DailyReview).filter(
        DailyReview.date >= start_date,
        DailyReview.mood.isnot(None)
    ).all()
    
    if len(reviews) < 5:
        return None
        
    # Map dates to mood
    mood_map = {r.date: r.mood for r in reviews}
    
    snaps = db.query(AnalyticsSnapshot).filter(
        AnalyticsSnapshot.date.in_(list(mood_map.keys()))
    ).all()
    
    if not snaps:
        return None
        
    # Group scores by mood (1-5)
    mood_groups = {1: [], 2: [], 3: [], 4: [], 5: []}
    
    for s in snaps:
        mood = mood_map.get(s.date)
        if mood in mood_groups:
            mood_groups[mood].append(s.productivity_score)
            
    # Calculate avg score for 'Good' mood (4-5) vs 'Bad' mood (1-2)
    good_mood_scores = mood_groups[4] + mood_groups[5]
    bad_mood_scores = mood_groups[1] + mood_groups[2]
    
    if not good_mood_scores or not bad_mood_scores:
        return None
        
    avg_good = sum(good_mood_scores) / len(good_mood_scores)
    avg_bad = sum(bad_mood_scores) / len(bad_mood_scores)
    
    diff = avg_good - avg_bad
    
    if diff > 15:
        return {
            "type": "positive",
            "text": "Your mood strongly correlates with your productivity. Taking care of your mental state yields better results."
        }
    elif diff < -15:
        return {
            "type": "neutral",
            "text": "Interestingly, your productivity is actually higher on days you report lower mood."
        }
    
    return None

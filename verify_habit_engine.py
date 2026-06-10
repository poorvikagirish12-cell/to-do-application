from datetime import datetime, timedelta, date
from backend.database import SessionLocal, engine
from backend.models.domain import Habit, HabitLog, HabitStatus, Streak, AnalyticsSnapshot
from backend.services.streak_service import update_habit_streak
from backend.schemas.domain import HabitLogUpdate
from backend.routers.habits import update_habit_progress
from backend.services.scheduler import evaluate_daily_habits
from unittest.mock import patch

# Recreate DB (or just ensure it works with existing DB)
# But we'll just insert into the existing DB for the test.
db = SessionLocal()

print("--- Testing Habit Completion Engine ---")

# 1. Create Habit
habit = Habit(name="Study", daily_goal=4.0, unit="hours", habit_type="numeric")
db.add(habit)
db.commit()
db.refresh(habit)
print(f"Created Habit: {habit.name} with goal {habit.daily_goal} {habit.unit}")

# Day 1: Today
today = datetime.utcnow().date()
print(f"\n--- Day 1: {today} ---")

# Update Progress: 3 hours
log_update = HabitLogUpdate(completed_value=3.0)
log1 = update_habit_progress(habit.id, log_update, db)
print(f"Progress: {log1.progress_percentage}% | Status: {log1.status}")
assert log1.progress_percentage == 75.0
assert log1.status == HabitStatus.IN_PROGRESS

# Update Progress again: 4 hours
log_update = HabitLogUpdate(completed_value=4.0)
log2 = update_habit_progress(habit.id, log_update, db)
print(f"Progress: {log2.progress_percentage}% | Status: {log2.status}")
assert log2.progress_percentage == 100.0
assert log2.status == HabitStatus.COMPLETED

streak = db.query(Streak).filter_by(entity_type='habit', entity_id=habit.id).first()
print(f"Streak: {streak.current_streak}")
assert streak.current_streak == 1

# Day 2: Next Day
tomorrow = today + timedelta(days=1)
print(f"\n--- Day 2: {tomorrow} ---")

# We mock datetime.utcnow() in the router to be tomorrow
class MockDatetime(datetime):
    @classmethod
    def utcnow(cls):
        return datetime.utcnow() + timedelta(days=1)

with patch('backend.routers.habits.datetime', MockDatetime):
    log_update = HabitLogUpdate(completed_value=4.0)
    log3 = update_habit_progress(habit.id, log_update, db)
    print(f"Progress: {log3.progress_percentage}% | Status: {log3.status}")
    
    db.refresh(streak)
    print(f"Streak: {streak.current_streak}")
    assert streak.current_streak == 2

# Day 3: Skip Day 3 (the day after tomorrow), and let evaluator run at 00:10 of Day 4
day3 = today + timedelta(days=2)
day4 = today + timedelta(days=3)
print(f"\n--- Day 3: Skipped ---")
print(f"--- Nightly Evaluator running on {day4} for Day 3 ---")

class MockDatetimeEvaluator(datetime):
    @classmethod
    def utcnow(cls):
        return datetime.utcnow() + timedelta(days=3) # "today" is Day 4, target_date is Day 3

with patch('backend.services.scheduler.datetime', MockDatetimeEvaluator):
    evaluate_daily_habits()

db.refresh(streak)
print(f"Streak after missing Day 3: {streak.current_streak}")
assert streak.current_streak == 0

snapshot = db.query(AnalyticsSnapshot).filter_by(date=day3).first()
print(f"Analytics Snapshot for {day3}:")
print(f"  Habit Efficiency: {snapshot.habit_efficiency}%")
print(f"  Completed Habits: {snapshot.completed_habits}")
print(f"  Missed Habits: {snapshot.missed_habits}")

db.close()
print("\n--- All tests passed! ---")

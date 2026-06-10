from datetime import datetime, timedelta, date
from backend.database import SessionLocal
from backend.models.domain import Task, Habit, HabitLog, HabitStatus, TaskStatus, Workspace, AnalyticsSnapshot, WorkspaceSnapshot, UserSettings
from backend.services.analytics_service import create_daily_snapshot

db = SessionLocal()
print("--- Testing Phase D: Productivity Engine ---")

# Setup Workspaces
study_ws = Workspace(name="Study")
fitness_ws = Workspace(name="Fitness")
db.add_all([study_ws, fitness_ws])
db.commit()
db.refresh(study_ws)
db.refresh(fitness_ws)

# Setup Target Date
target_date = datetime.utcnow().date()
target_dt = datetime.combine(target_date, datetime.min.time())

# Study: Task Complete (Critical), Habit Complete
t1 = Task(title="Study React", priority="critical", workspace_id=study_ws.id, due_date=target_dt, status=TaskStatus.COMPLETED)
h1 = Habit(name="Read Docs", daily_goal=1.0, unit="times", habit_type="binary", workspace_id=study_ws.id)
db.add_all([t1, h1])
db.commit()

hl1 = HabitLog(habit_id=h1.id, date=target_date, target_value=1.0, completed_value=1.0, progress_percentage=100.0, status=HabitStatus.COMPLETED)

# Fitness: Task Missed (High), Habit Missed
t2 = Task(title="Gym", priority="high", workspace_id=fitness_ws.id, due_date=target_dt, status=TaskStatus.MISSED)
h2 = Habit(name="Drink Water", daily_goal=3.0, unit="liters", habit_type="numeric", workspace_id=fitness_ws.id)
db.add_all([t2, h2])
db.commit()

# Note: The scheduler usually creates missed habit logs, we'll create it directly for this test
hl2 = HabitLog(habit_id=h2.id, date=target_date, target_value=3.0, completed_value=0.0, progress_percentage=0.0, status=HabitStatus.MISSED)

db.add_all([hl1, hl2])
db.commit()

# Run the Analytics Service Daily Snapshot logic
snapshot = create_daily_snapshot(db, target_date)

print(f"\nOverall Snapshot generated:")
print(f"  Task Efficiency: {snapshot.task_efficiency}%")
print(f"  Habit Efficiency: {snapshot.habit_efficiency}%")
print(f"  Productivity Score: {snapshot.productivity_score}%")
print(f"  Completed Tasks/Habits: {snapshot.completed_tasks} / {snapshot.completed_habits}")
print(f"  Missed Tasks/Habits: {snapshot.missed_tasks} / {snapshot.missed_habits}")

study_snap = db.query(WorkspaceSnapshot).filter_by(date=target_date, workspace_id=study_ws.id).first()
fitness_snap = db.query(WorkspaceSnapshot).filter_by(date=target_date, workspace_id=fitness_ws.id).first()

print(f"\nWorkspace Comparison:")
print(f"  Study Score: {study_snap.overall_score}%")
print(f"  Fitness Score: {fitness_snap.overall_score}%")

assert study_snap.overall_score > fitness_snap.overall_score
assert study_snap.overall_score == 100.0
assert fitness_snap.overall_score == 0.0

print("\nAll Productivity Engine tests passed successfully!")

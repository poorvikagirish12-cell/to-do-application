from datetime import date, timedelta, datetime, time
from sqlalchemy.orm import Session
from backend.models.domain import Task, HabitLog, Habit, Workspace, AnalyticsSnapshot, WorkspaceSnapshot, UserSettings, TaskStatus, HabitStatus, Streak
from backend.core.logging import logger

def get_task_weights(db: Session):
    settings = db.query(UserSettings).first()
    if not settings:
        return {"critical": 10, "high": 7, "medium": 5, "low": 3}
    return {
        "critical": settings.priority_critical_weight,
        "high": settings.priority_high_weight,
        "medium": settings.priority_medium_weight,
        "low": settings.priority_low_weight,
        "none": 3 # Default for None
    }

def calculate_task_efficiency(db: Session, target_date: date, workspace_id: int = None):
    weights = get_task_weights(db)
    
    start_dt = datetime.combine(target_date, time.min)
    end_dt = datetime.combine(target_date, time.max)
    query = db.query(Task).filter(Task.due_date >= start_dt, Task.due_date <= end_dt)
    if workspace_id is not None:
        query = query.filter(Task.workspace_id == workspace_id)
        
    tasks = query.all()
    
    sum_completed = 0
    sum_total = 0
    completed_count = 0
    missed_count = 0
    
    for task in tasks:
        w = weights.get((task.priority or "none").lower(), 3)
        sum_total += w
        if task.status == TaskStatus.COMPLETED:
            sum_completed += w
            completed_count += 1
        elif task.status == TaskStatus.MISSED:
            missed_count += 1
            
    efficiency = (sum_completed / sum_total * 100) if sum_total > 0 else 0.0
    return efficiency, completed_count, missed_count

def calculate_habit_efficiency(db: Session, target_date: date, workspace_id: int = None):
    query = db.query(HabitLog, Habit).join(Habit, HabitLog.habit_id == Habit.id).filter(HabitLog.date == target_date)
    
    if workspace_id is not None:
        query = query.filter(Habit.workspace_id == workspace_id)
        
    logs = query.all()
    
    sum_completed = 0.0
    sum_target = 0.0
    completed_count = 0
    missed_count = 0
    
    for log, habit in logs:
        sum_target += log.target_value
        sum_completed += log.completed_value
        if log.status == HabitStatus.COMPLETED:
            completed_count += 1
        elif log.status == HabitStatus.MISSED:
            missed_count += 1
            
    efficiency = (sum_completed / sum_target * 100) if sum_target > 0 else 0.0
    return efficiency, completed_count, missed_count

def calculate_productivity_score(task_eff: float, habit_eff: float) -> float:
    return (0.6 * task_eff) + (0.4 * habit_eff)

def calculate_workspace_efficiency(db: Session, target_date: date):
    workspaces = db.query(Workspace).all()
    
    for ws in workspaces:
        task_eff, t_comp, t_miss = calculate_task_efficiency(db, target_date, ws.id)
        habit_eff, h_comp, h_miss = calculate_habit_efficiency(db, target_date, ws.id)
        
        score = calculate_productivity_score(task_eff, habit_eff)
        
        snapshot = db.query(WorkspaceSnapshot).filter(
            WorkspaceSnapshot.date == target_date,
            WorkspaceSnapshot.workspace_id == ws.id
        ).first()
        
        if not snapshot:
            snapshot = WorkspaceSnapshot(date=target_date, workspace_id=ws.id)
            db.add(snapshot)
            
        snapshot.task_efficiency = task_eff
        snapshot.habit_efficiency = habit_eff
        snapshot.overall_score = score
        snapshot.completed_tasks = t_comp
        snapshot.missed_tasks = t_miss
        snapshot.completed_habits = h_comp
        snapshot.missed_habits = h_miss
        
    db.commit()

def create_daily_snapshot(db: Session, target_date: date):
    logger.info(f"Generating analytics snapshot for {target_date}")
    
    # 1. Finalize missed tasks due on or before target_date
    end_dt = datetime.combine(target_date, time.max)
    overdue_tasks = db.query(Task).filter(
        Task.due_date <= end_dt,
        Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS])
    ).all()
    
    for task in overdue_tasks:
        task.status = TaskStatus.MISSED
    db.commit()
    
    # Note: Habits are finalized in the scheduler before this is called
    
    # 2. Overall Efficiencies
    task_eff, t_comp, t_miss = calculate_task_efficiency(db, target_date)
    habit_eff, h_comp, h_miss = calculate_habit_efficiency(db, target_date)
    score = calculate_productivity_score(task_eff, habit_eff)
    
    # 3. Workspace Efficiencies
    calculate_workspace_efficiency(db, target_date)
    
    # 4. Streaks
    streaks = db.query(Streak).filter(Streak.entity_type == 'habit', Streak.current_streak > 0).all()
    active_streaks_count = len(streaks)
    longest_streak_val = max([s.longest_streak for s in streaks]) if streaks else 0
    
    # 5. Fetch previous day's snapshot for delta
    prev_date = target_date - timedelta(days=1)
    prev_snapshot = db.query(AnalyticsSnapshot).filter(AnalyticsSnapshot.date == prev_date).first()
    prev_score = prev_snapshot.productivity_score if prev_snapshot else 0.0
    delta = score - prev_score
    
    # 6. Save Snapshot
    snapshot = db.query(AnalyticsSnapshot).filter(AnalyticsSnapshot.date == target_date).first()
    if not snapshot:
        snapshot = AnalyticsSnapshot(date=target_date)
        db.add(snapshot)
        
    snapshot.task_efficiency = task_eff
    snapshot.habit_efficiency = habit_eff
    snapshot.productivity_score = score
    snapshot.productivity_delta = delta
    snapshot.completed_tasks = t_comp
    snapshot.missed_tasks = t_miss
    snapshot.completed_habits = h_comp
    snapshot.missed_habits = h_miss
    snapshot.active_streaks = active_streaks_count
    snapshot.longest_streak = longest_streak_val
    
    db.commit()
    return snapshot

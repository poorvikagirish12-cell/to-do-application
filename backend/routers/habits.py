from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.schemas.domain import Habit, HabitCreate, HabitUpdate, HabitLog, HabitLogUpdate
from backend.models.domain import HabitStatus
from backend.repositories import habit_repo
from backend.repositories.habit_log import habit_log_repo
from backend.services.streak_service import update_habit_streak
from backend.services.notification_service import schedule_habit_notifications
from datetime import datetime

router = APIRouter(prefix="/habits", tags=["habits"])

@router.get("/", response_model=List[Habit])
def read_habits(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return habit_repo.get_multi(db, skip=skip, limit=limit)

@router.post("/", response_model=Habit)
def create_habit(habit_in: HabitCreate, db: Session = Depends(get_db)):
    habit = habit_repo.create(db, obj_in=habit_in)
    schedule_habit_notifications(db, habit, datetime.utcnow().date())
    return habit

@router.get("/{habit_id}", response_model=Habit)
def read_habit(habit_id: int, db: Session = Depends(get_db)):
    habit = habit_repo.get(db, id=habit_id)
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    return habit

@router.put("/{habit_id}", response_model=Habit)
def update_habit(habit_id: int, habit_in: HabitUpdate, db: Session = Depends(get_db)):
    habit = habit_repo.get(db, id=habit_id)
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    return habit_repo.update(db, db_obj=habit, obj_in=habit_in)

@router.delete("/{habit_id}", response_model=Habit)
def delete_habit(habit_id: int, db: Session = Depends(get_db)):
    habit = habit_repo.get(db, id=habit_id)
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    return habit_repo.remove(db, id=habit_id)

@router.post("/{habit_id}/progress", response_model=HabitLog)
def update_habit_progress(habit_id: int, log_update: HabitLogUpdate, db: Session = Depends(get_db)):
    habit = habit_repo.get(db, id=habit_id)
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
        
    today = datetime.utcnow().date()
    log = habit_log_repo.get_by_habit_and_date(db, habit_id, today)
    
    # Calculate progress
    if log_update.completed_value is not None:
        completed = log_update.completed_value
        target = habit.daily_goal
        
        # Determine status
        progress_pct = (completed / target) * 100 if target > 0 else 0
        if completed >= target:
            status = HabitStatus.COMPLETED
        else:
            status = HabitStatus.IN_PROGRESS
            
        if not log:
            # Create
            log = habit_log_repo.model(
                habit_id=habit_id,
                date=today,
                target_value=target,
                completed_value=completed,
                progress_percentage=progress_pct,
                status=status,
                completed_at=datetime.utcnow() if status == HabitStatus.COMPLETED else None
            )
            db.add(log)
            db.commit()
            db.refresh(log)
        else:
            # Update
            log.completed_value = completed
            log.progress_percentage = progress_pct
            
            # If newly completed today
            if status == HabitStatus.COMPLETED and log.status != HabitStatus.COMPLETED:
                log.completed_at = datetime.utcnow()
                
            log.status = status
            db.commit()
            db.refresh(log)
            
        # Update streak if newly completed
        if status == HabitStatus.COMPLETED:
            update_habit_streak(db, habit_id, True, today)
            
        return log
        
    raise HTTPException(status_code=400, detail="completed_value is required")

@router.get("/{habit_id}/today", response_model=HabitLog)
def get_habit_today(habit_id: int, db: Session = Depends(get_db)):
    today = datetime.utcnow().date()
    log = habit_log_repo.get_by_habit_and_date(db, habit_id, today)
    if not log:
        # Return a dummy empty one or 404, let's return 404
        raise HTTPException(status_code=404, detail="No log for today yet")
    return log

@router.get("/{habit_id}/history", response_model=List[HabitLog])
def get_habit_history(habit_id: int, db: Session = Depends(get_db)):
    return habit_log_repo.get_history_by_habit(db, habit_id)

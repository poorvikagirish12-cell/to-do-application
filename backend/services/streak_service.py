from datetime import date
from sqlalchemy.orm import Session
from backend.models.domain import Streak

def update_habit_streak(db: Session, habit_id: int, completed_today: bool, log_date: date):
    """
    Updates the streak for a habit.
    If completed_today is True, increments current_streak.
    If completed_today is False (missed), resets current_streak.
    Protects against multiple increments on the same day.
    """
    streak = db.query(Streak).filter(
        Streak.entity_type == 'habit',
        Streak.entity_id == habit_id
    ).first()
    
    if not streak:
        streak = Streak(
            entity_type='habit',
            entity_id=habit_id,
            current_streak=0,
            longest_streak=0
        )
        db.add(streak)
        
    if completed_today:
        if streak.last_completed_date == log_date:
            # Already counted today
            return streak
            
        streak.current_streak += 1
        if streak.current_streak > streak.longest_streak:
            streak.longest_streak = streak.current_streak
        streak.last_completed_date = log_date
    else:
        # Missed
        streak.current_streak = 0
        
    db.commit()
    db.refresh(streak)
    return streak

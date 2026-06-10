from typing import Optional, List
from sqlalchemy.orm import Session
from datetime import date
from backend.repositories.base import BaseRepository
from backend.models.domain import HabitLog
from backend.schemas.domain import HabitLogCreate, HabitLogUpdate

class HabitLogRepository(BaseRepository[HabitLog, HabitLogCreate, HabitLogUpdate]):
    def get_by_habit_and_date(self, db: Session, habit_id: int, log_date: date) -> Optional[HabitLog]:
        return db.query(self.model).filter(
            self.model.habit_id == habit_id,
            self.model.date == log_date
        ).first()
        
    def get_history_by_habit(self, db: Session, habit_id: int) -> List[HabitLog]:
        return db.query(self.model).filter(
            self.model.habit_id == habit_id
        ).order_by(self.model.date.desc()).all()

habit_log_repo = HabitLogRepository(HabitLog)

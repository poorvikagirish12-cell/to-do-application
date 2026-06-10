from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime, date
from backend.repositories.base import BaseRepository
from backend.models.domain import Task
from backend.schemas.domain import TaskCreate, TaskUpdate

class TaskRepository(BaseRepository[Task, TaskCreate, TaskUpdate]):
    def get_tasks_for_today(self, db: Session) -> List[Task]:
        today = date.today()
        # simplified for sqlite date querying
        return db.query(self.model).all() # TODO: filter by due_date == today

task_repo = TaskRepository(Task)

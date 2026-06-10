from backend.repositories.base import BaseRepository
from backend.models.domain import Habit
from backend.schemas.domain import HabitCreate, HabitUpdate

class HabitRepository(BaseRepository[Habit, HabitCreate, HabitUpdate]):
    pass

habit_repo = HabitRepository(Habit)

from typing import Optional, List, Any
from datetime import datetime, date
from pydantic import BaseModel
from backend.models.domain import TaskStatus, NotificationStatus, HabitStatus, NotificationType
from backend.schemas.base import BaseDBModel

# UserSettings
class UserSettingsBase(BaseModel):
    user_name: Optional[str] = "User"
    phone_number: Optional[str] = None
    theme: Optional[str] = "dark"
    notification_preferences: Optional[str] = "desktop"
    priority_critical_weight: Optional[int] = 10
    priority_high_weight: Optional[int] = 7
    priority_medium_weight: Optional[int] = 5
    priority_low_weight: Optional[int] = 3

class UserSettingsCreate(UserSettingsBase):
    pass

class UserSettingsUpdate(UserSettingsBase):
    pass

class UserSettings(BaseDBModel, UserSettingsBase):
    pass

# Workspace
class WorkspaceBase(BaseModel):
    name: str
    icon: Optional[str] = None
    color: Optional[str] = None

class WorkspaceCreate(WorkspaceBase):
    pass

class WorkspaceUpdate(WorkspaceBase):
    name: Optional[str] = None

class Workspace(BaseDBModel, WorkspaceBase):
    pass

# Task
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    workspace_id: Optional[int] = None
    priority: Optional[str] = "medium"
    status: Optional[TaskStatus] = TaskStatus.PENDING
    due_date: Optional[datetime] = None
    reminder_time: Optional[datetime] = None
    advance_offsets_days: Optional[str] = None
    is_recurring: Optional[bool] = False
    recurrence_pattern: Optional[str] = None

class TaskCreate(TaskBase):
    pass

class TaskUpdate(TaskBase):
    title: Optional[str] = None

class Task(BaseDBModel, TaskBase):
    pass

# Habit
class HabitBase(BaseModel):
    name: str
    workspace_id: Optional[int] = None
    habit_type: Optional[str] = "numeric"
    daily_goal: float
    unit: str
    reminder_time: Optional[str] = None
    reminder_offset_minutes: Optional[int] = None

class HabitCreate(HabitBase):
    pass

class HabitUpdate(HabitBase):
    name: Optional[str] = None
    daily_goal: Optional[float] = None
    unit: Optional[str] = None

class Habit(BaseDBModel, HabitBase):
    pass

# HabitLog
class HabitLogBase(BaseModel):
    habit_id: int
    date: date
    target_value: float
    completed_value: float
    progress_percentage: float
    status: HabitStatus
    completed_at: Optional[datetime] = None

class HabitLogCreate(HabitLogBase):
    pass

class HabitLogUpdate(BaseModel):
    completed_value: Optional[float] = None
    progress_percentage: Optional[float] = None
    status: Optional[HabitStatus] = None
    completed_at: Optional[datetime] = None

class HabitLog(BaseDBModel, HabitLogBase):
    pass

# Tracker
class TrackerBase(BaseModel):
    name: str
    workspace_id: Optional[int] = None
    goal_value: float
    goal_unit: str

class TrackerCreate(TrackerBase):
    pass

class TrackerUpdate(TrackerBase):
    name: Optional[str] = None
    goal_value: Optional[float] = None
    goal_unit: Optional[str] = None

class Tracker(BaseDBModel, TrackerBase):
    pass

# Dashboard
class DashboardSummary(BaseModel):
    productivity_score: float
    today_tasks: int
    completed_tasks: int
    active_streaks: int
    focus_hours_today: float
    workspace_summary: List[Any]

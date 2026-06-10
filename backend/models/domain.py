from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Enum, DateTime, Date, Text, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime, date
import enum

class NotificationChannel(str, enum.Enum):
    DESKTOP = "desktop"
    TELEGRAM = "telegram"
from backend.models.base import BaseModel

class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    PARTIALLY_COMPLETED = "partially_completed"
    MISSED = "missed"
    CANCELLED = "cancelled"

class NotificationType(str, enum.Enum):
    ADVANCE = "advance"
    SCHEDULED = "scheduled"
    HABIT = "habit"
    DAILY_REVIEW = "daily_review"
    REPORT = "report"

class NotificationStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    CANCELLED = "cancelled"

class HabitStatus(str, enum.Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    MISSED = "missed"

class UserSettings(BaseModel):
    __tablename__ = "user_settings"
    user_name = Column(String, default="User")
    phone_number = Column(String, nullable=True)
    theme = Column(String, default="dark")
    notification_preferences = Column(String, default="desktop")
    priority_critical_weight = Column(Integer, default=10)
    priority_high_weight = Column(Integer, default=7)
    priority_medium_weight = Column(Integer, default=5)
    priority_low_weight = Column(Integer, default=3)
    telegram_enabled = Column(Boolean, default=False)
    telegram_chat_id = Column(String, nullable=True)

class Workspace(BaseModel):
    __tablename__ = "workspaces"
    name = Column(String, nullable=False)
    icon = Column(String, nullable=True)
    color = Column(String, nullable=True)
    
    tasks = relationship("Task", back_populates="workspace")
    habits = relationship("Habit", back_populates="workspace")
    trackers = relationship("Tracker", back_populates="workspace")
    focus_sessions = relationship("FocusSession", back_populates="workspace")

class Task(BaseModel):
    __tablename__ = "tasks"
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=True)
    priority = Column(String, default="medium") # critical, high, medium, low
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, index=True)
    due_date = Column(DateTime(timezone=True), nullable=True, index=True)
    reminder_time = Column(DateTime(timezone=True), nullable=True)
    advance_offsets_days = Column(String, nullable=True) # e.g. "1,3,7"
    is_recurring = Column(Boolean, default=False)
    recurrence_pattern = Column(String, nullable=True) # daily, weekly, monthly
    
    workspace = relationship("Workspace", back_populates="tasks")
    logs = relationship("TaskLog", back_populates="task")
    notifications = relationship("Notification", back_populates="task")
    focus_sessions = relationship("FocusSession", back_populates="task")

class TaskLog(BaseModel):
    __tablename__ = "task_logs"
    task_id = Column(Integer, ForeignKey("tasks.id"))
    status_changed_to = Column(Enum(TaskStatus))
    notes = Column(Text, nullable=True)
    
    task = relationship("Task", back_populates="logs")

class Habit(BaseModel):
    __tablename__ = "habits"
    name = Column(String, nullable=False)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=True)
    habit_type = Column(String, default="numeric") # numeric or binary
    daily_goal = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    reminder_time = Column(String, nullable=True) # Time of day, e.g. "06:00"
    reminder_offset_minutes = Column(Integer, nullable=True) # e.g. 5, 10, 15
    
    workspace = relationship("Workspace", back_populates="habits")
    logs = relationship("HabitLog", back_populates="habit")
    notifications = relationship("Notification", back_populates="habit")

class HabitLog(BaseModel):
    __tablename__ = "habit_logs"
    habit_id = Column(Integer, ForeignKey("habits.id"))
    date = Column(Date, nullable=False)
    target_value = Column(Float, nullable=False, default=1.0)
    completed_value = Column(Float, default=0.0)
    progress_percentage = Column(Float, default=0.0)
    status = Column(Enum(HabitStatus), default=HabitStatus.NOT_STARTED)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    habit = relationship("Habit", back_populates="logs")

class Tracker(BaseModel):
    __tablename__ = "trackers"
    name = Column(String, nullable=False)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=True)
    goal_value = Column(Float, nullable=False)
    goal_unit = Column(String, nullable=False)
    
    workspace = relationship("Workspace", back_populates="trackers")
    logs = relationship("TrackerLog", back_populates="tracker")

class TrackerLog(BaseModel):
    __tablename__ = "tracker_logs"
    tracker_id = Column(Integer, ForeignKey("trackers.id"))
    date = Column(Date, nullable=False)
    value = Column(Float, default=0.0)
    
    tracker = relationship("Tracker", back_populates="logs")

class Notification(BaseModel):
    __tablename__ = "notifications"
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    habit_id = Column(Integer, ForeignKey("habits.id"), nullable=True)
    notification_type = Column(Enum(NotificationType), default=NotificationType.SCHEDULED)
    channel = Column(String, default="desktop") # desktop, whatsapp, sms
    message = Column(String, nullable=False)
    scheduled_time = Column(DateTime(timezone=True), nullable=False, index=True)
    status = Column(Enum(NotificationStatus), default=NotificationStatus.PENDING, index=True)
    retry_count = Column(Integer, default=0)
    
    __table_args__ = (
        CheckConstraint('task_id IS NOT NULL OR habit_id IS NOT NULL', name='check_task_or_habit'),
    )

    task = relationship("Task", back_populates="notifications")
    habit = relationship("Habit", back_populates="notifications")

class DailyReview(BaseModel):
    __tablename__ = "daily_reviews"
    date = Column(Date, nullable=False, unique=True, index=True)
    productivity_rating = Column(Integer, nullable=True) # 1-10
    mood = Column(Integer, nullable=True) # 1-5
    energy_level = Column(Integer, nullable=True) # 1-5
    stress_level = Column(Integer, nullable=True) # 1-5
    notes = Column(Text, nullable=True)

class FocusSession(BaseModel):
    __tablename__ = "focus_sessions"
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=True)
    start_time = Column(DateTime(timezone=True), nullable=False, index=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    planned_minutes = Column(Integer, nullable=False)
    actual_minutes = Column(Integer, nullable=True)
    status = Column(String, default="active")
    
    task = relationship("Task", back_populates="focus_sessions")
    workspace = relationship("Workspace", back_populates="focus_sessions")

class Streak(BaseModel):
    __tablename__ = "streaks"
    entity_type = Column(String, nullable=False) # 'habit', 'task', etc.
    entity_id = Column(Integer, nullable=False)
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    last_completed_date = Column(Date, nullable=True)

class AnalyticsSnapshot(BaseModel):
    __tablename__ = "analytics_snapshots"
    date = Column(Date, nullable=False, unique=True)
    task_efficiency = Column(Float, default=0.0)
    habit_efficiency = Column(Float, default=0.0)
    productivity_score = Column(Float, default=0.0)
    productivity_delta = Column(Float, default=0.0)
    focus_hours = Column(Float, default=0.0)
    completed_tasks = Column(Integer, default=0)
    missed_tasks = Column(Integer, default=0)
    completed_habits = Column(Integer, default=0)
    missed_habits = Column(Integer, default=0)
    active_streaks = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)

class WorkspaceSnapshot(BaseModel):
    __tablename__ = "workspace_snapshots"
    date = Column(Date, nullable=False)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=False)
    task_efficiency = Column(Float, default=0.0)
    habit_efficiency = Column(Float, default=0.0)
    overall_score = Column(Float, default=0.0)
    completed_tasks = Column(Integer, default=0)
    missed_tasks = Column(Integer, default=0)
    completed_habits = Column(Integer, default=0)
    missed_habits = Column(Integer, default=0)
    
    workspace = relationship("Workspace")

class Report(BaseModel):
    __tablename__ = "reports"
    report_type = Column(String, nullable=False) # daily, weekly, monthly
    date_generated = Column(DateTime(timezone=True), nullable=False)
    data = Column(Text, nullable=False) # JSON stringified

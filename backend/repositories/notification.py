from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
from backend.repositories.base import BaseRepository
from backend.models.domain import Notification, NotificationStatus, NotificationType
from pydantic import BaseModel
from typing import Optional

class NotificationCreate(BaseModel):
    task_id: Optional[int] = None
    habit_id: Optional[int] = None
    notification_type: NotificationType = NotificationType.SCHEDULED
    channel: str = "desktop"
    message: str
    scheduled_time: datetime
    
class NotificationUpdate(BaseModel):
    status: NotificationStatus
    retry_count: int

class NotificationRepository(BaseRepository[Notification, NotificationCreate, NotificationUpdate]):
    def get_pending_notifications(self, db: Session, up_to_time: datetime) -> List[Notification]:
        return db.query(self.model).filter(
            self.model.status == NotificationStatus.PENDING,
            self.model.scheduled_time <= up_to_time
        ).all()

    def get_notification_by_habit_and_time(self, db: Session, habit_id: int, scheduled_time: datetime) -> Optional[Notification]:
        return db.query(self.model).filter(
            self.model.habit_id == habit_id,
            self.model.scheduled_time == scheduled_time,
            self.model.status != NotificationStatus.CANCELLED
        ).first()

notification_repo = NotificationRepository(Notification)

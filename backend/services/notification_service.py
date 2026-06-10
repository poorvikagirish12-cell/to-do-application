import platform
from datetime import datetime, timedelta, date
from backend.core.logging import logger
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.models.domain import Task, Habit, NotificationType, NotificationStatus
from backend.repositories.notification import notification_repo, NotificationCreate
from backend.repositories import habit_repo

def send_desktop_notification(title: str, message: str):
    """Sends a native desktop notification."""
    try:
        from plyer import notification
        notification.notify(
            title=title,
            message=message,
            app_name="TaskFlow AI",
            timeout=10
        )
        logger.info(f"Desktop notification sent: {title}")
        return True
    except Exception as e:
        logger.error(f"Failed to send desktop notification via plyer: {e}")
        # Fallback for Windows if plyer fails
        if platform.system() == "Windows":
            try:
                from win10toast import ToastNotifier
                toaster = ToastNotifier()
                toaster.show_toast(
                    title=title,
                    msg=message,
                    duration=10,
                    threaded=True
                )
                logger.info(f"Desktop notification sent via win10toast: {title}")
                return True
            except Exception as e2:
                logger.error(f"Failed to send desktop notification via win10toast: {e2}")
        return False

def dispatch_notification(channel: str, title: str, message: str) -> bool:
    """Dispatches a notification to the specified channel."""
    if channel == "desktop":
        return send_desktop_notification(title, message)
    elif channel == "whatsapp":
        logger.warning("WhatsApp channel not yet implemented.")
        return False
    elif channel == "sms":
        logger.warning("SMS channel not yet implemented.")
        return False
    else:
        logger.error(f"Unknown notification channel: {channel}")
        return False

def schedule_task_notifications(db: Session, task: Task):
    if not task.due_date:
        return
        
    now = datetime.utcnow()
    
    # 1. Advance Reminders
    if task.advance_offsets_days:
        try:
            offsets = [int(x.strip()) for x in task.advance_offsets_days.split(",") if x.strip()]
            for offset in offsets:
                reminder_time = task.due_date - timedelta(days=offset)
                if reminder_time > now:
                    notif_in = NotificationCreate(
                        task_id=task.id,
                        notification_type=NotificationType.ADVANCE,
                        channel="desktop",
                        message=f"Advance Reminder: {task.title} is due in {offset} days.",
                        scheduled_time=reminder_time
                    )
                    notification_repo.create(db, obj_in=notif_in)
        except Exception as e:
            logger.error(f"Error parsing advance_offsets_days for task {task.id}: {e}")
            
    # 2. Due-Time Reminder (Scheduled)
    if task.due_date > now:
        notif_in = NotificationCreate(
            task_id=task.id,
            notification_type=NotificationType.SCHEDULED,
            channel="desktop",
            message=f"Task Due: {task.title}",
            scheduled_time=task.due_date
        )
        notification_repo.create(db, obj_in=notif_in)

def reschedule_task_notifications(db: Session, task: Task):
    """Deletes existing pending notifications and regenerates them based on new due date."""
    # Find existing pending notifications for this task
    pending = db.query(notification_repo.model).filter(
        notification_repo.model.task_id == task.id,
        notification_repo.model.status == NotificationStatus.PENDING
    ).all()
    
    for p in pending:
        db.delete(p)
    db.commit()
    
    # Regenerate
    schedule_task_notifications(db, task)

def schedule_habit_notifications(db: Session, habit: Habit, target_date: date):
    """Schedules a notification for a habit on a specific date."""
    if not habit.reminder_time:
        return
        
    try:
        # reminder_time is "HH:MM"
        hour_str, min_str = habit.reminder_time.split(":")
        habit_dt = datetime(
            year=target_date.year,
            month=target_date.month,
            day=target_date.day,
            hour=int(hour_str),
            minute=int(min_str)
        )
        
        offset_minutes = habit.reminder_offset_minutes or 0
        scheduled_time = habit_dt - timedelta(minutes=offset_minutes)
        
        now = datetime.utcnow()
        if scheduled_time < now:
            # Past time
            return
            
        # Check for duplicates
        existing = notification_repo.get_notification_by_habit_and_time(db, habit.id, scheduled_time)
        if existing:
            logger.info(f"Notification already exists for habit {habit.id} at {scheduled_time}")
            return
            
        notif_in = NotificationCreate(
            habit_id=habit.id,
            notification_type=NotificationType.HABIT,
            channel="desktop",
            message=f"Habit Reminder: {habit.name}",
            scheduled_time=scheduled_time
        )
        notification_repo.create(db, obj_in=notif_in)
        
    except Exception as e:
        logger.error(f"Error scheduling habit notification for habit {habit.id}: {e}")

def generate_daily_habit_notifications():
    """Nightly scheduler job: generates notifications for tomorrow's habits."""
    logger.info("Running generate_daily_habit_notifications...")
    db = SessionLocal()
    try:
        tomorrow = datetime.utcnow().date() + timedelta(days=1)
        # Fetch all habits (you could filter by active ones if you have an active flag)
        habits = db.query(Habit).all()
        for habit in habits:
            schedule_habit_notifications(db, habit, tomorrow)
    except Exception as e:
        logger.error(f"Error generating daily habit notifications: {e}")
    finally:
        db.close()

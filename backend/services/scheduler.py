import pytz
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from backend.database import SessionLocal
from backend.repositories.notification import notification_repo
from backend.models.domain import NotificationStatus, DailyReview, HabitLog, HabitStatus, AnalyticsSnapshot, Habit, Streak, NotificationType, UserSettings
from backend.services.notification_service import send_desktop_notification, generate_daily_habit_notifications
from backend.services.streak_service import update_habit_streak
from backend.services.telegram_service import send_telegram
from backend.services.analytics_service import create_daily_snapshot
from backend.core.logging import logger

scheduler = BackgroundScheduler(timezone=pytz.UTC)

def process_notification_queue():
    """Job 1: Process the notification queue every minute."""
    logger.info("Running process_notification_queue job...")
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        pending_notifications = notification_repo.get_pending_notifications(db, up_to_time=now)
        
        user_settings = db.query(UserSettings).first()

        for notif in pending_notifications:
            title = "Task Reminder"
            if notif.task:
                title = notif.task.title
                
            # Always send desktop notification
            desktop_success = send_desktop_notification(title=title, message=notif.message)
            
            telegram_success = True
            # Send Telegram if enabled
            if user_settings and user_settings.telegram_enabled and user_settings.telegram_chat_id:
                tg_message = notif.message
                if notif.notification_type == NotificationType.SCHEDULED and notif.task:
                    tg_message = f"📌 *Task Reminder*\n\nTask: {notif.task.title}\nDue: {notif.task.due_date}\n\nTaskFlow AI"
                elif notif.notification_type == NotificationType.ADVANCE and notif.task:
                    tg_message = f"⏰ *Upcoming Task*\n\nTask: {notif.task.title}\nDue: {notif.task.due_date}\n\nTaskFlow AI"
                elif notif.notification_type == NotificationType.HABIT and notif.habit:
                    tg_message = f"🏃 *Habit Reminder*\n\n{notif.habit.name}\nStarts in 5 minutes.\n\nTaskFlow AI"
                
                telegram_success = send_telegram(user_settings.telegram_chat_id, tg_message)
            
            # Deem success if at least one works (or if we didn't try telegram)
            success = desktop_success or telegram_success
            
            if success:
                notif.status = NotificationStatus.SENT
            else:
                notif.retry_count += 1
                if notif.retry_count >= 3:
                    notif.status = NotificationStatus.FAILED
            
            db.add(notif)
            
        if pending_notifications:
            db.commit()
            
    except Exception as e:
        logger.error(f"Error in process_notification_queue: {e}")
    finally:
        db.close()

def create_daily_review():
    """Job 3: Create Daily Review at 9 PM."""
    logger.info("Running create_daily_review job...")
    db = SessionLocal()
    try:
        today = datetime.utcnow().date()
        existing = db.query(DailyReview).filter(DailyReview.date == today).first()
        if not existing:
            review = DailyReview(date=today)
            db.add(review)
            db.commit()
            logger.info("Daily review entry created for today.")
            
            # Send daily review notification
            title = "Daily Review"
            msg = "How productive was your day? Open TaskFlow AI and complete today's review."
            send_desktop_notification(title, msg)
            
            user_settings = db.query(UserSettings).first()
            if user_settings and user_settings.telegram_enabled and user_settings.telegram_chat_id:
                tg_msg = f"📝 *Daily Review*\n\nHow productive was your day?\nOpen TaskFlow AI and complete today's review."
                send_telegram(user_settings.telegram_chat_id, tg_msg)
    except Exception as e:
        logger.error(f"Error in create_daily_review: {e}")
    finally:
        db.close()

def evaluate_daily_habits():
    """Job 5: Evaluate habits for yesterday at 00:10 AM, generating the AnalyticsSnapshot."""
    logger.info("Running evaluate_daily_habits job...")
    db = SessionLocal()
    try:
        # Evaluate for yesterday
        target_date = datetime.utcnow().date() - timedelta(days=1)
        habits = db.query(Habit).all()
        
        # Habits are evaluated here
        sum_completed = 0.0
        sum_target = 0.0
        
        for habit in habits:
            log = db.query(HabitLog).filter(
                HabitLog.habit_id == habit.id,
                HabitLog.date == target_date
            ).first()
            
            if not log:
                # No log means 0 progress
                log = HabitLog(
                    habit_id=habit.id,
                    date=target_date,
                    target_value=habit.daily_goal,
                    completed_value=0.0,
                    progress_percentage=0.0,
                    status=HabitStatus.MISSED
                )
                db.add(log)
                update_habit_streak(db, habit.id, False, target_date)
            else:
                if log.status in [HabitStatus.NOT_STARTED, HabitStatus.IN_PROGRESS]:
                    log.status = HabitStatus.MISSED
                    update_habit_streak(db, habit.id, False, target_date)
        
        db.commit()
        
        # 2. Let analytics service handle the efficiencies, score, workspace, and snapshot
        create_daily_snapshot(db, target_date)
        
        logger.info(f"Daily habits evaluated and snapshot created for {target_date}.")
        
    except Exception as e:
        logger.error(f"Error in evaluate_daily_habits: {e}")
    finally:
        db.close()

def setup_scheduler():
    """Initializes and starts the APScheduler."""
    # Job 1: Process notification queue every minute
    scheduler.add_job(
        process_notification_queue, 
        'interval', 
        minutes=1, 
        id='process_notification_queue',
        replace_existing=True
    )
    
    # Job 3: Create Daily Review at 9 PM
    scheduler.add_job(
        create_daily_review,
        'cron',
        hour=21,
        minute=0,
        id='create_daily_review',
        replace_existing=True
    )
    
    # Job 4: Generate tomorrow's habit notifications at 00:05 AM
    scheduler.add_job(
        generate_daily_habit_notifications,
        'cron',
        hour=0,
        minute=5,
        id='generate_daily_habit_notifications',
        replace_existing=True
    )
    
    # Job 5: Evaluate Daily Habits at 00:10 AM
    scheduler.add_job(
        evaluate_daily_habits,
        'cron',
        hour=0,
        minute=10,
        id='evaluate_daily_habits',
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("APScheduler started successfully.")
    
def shutdown_scheduler():
    scheduler.shutdown()
    logger.info("APScheduler shut down.")

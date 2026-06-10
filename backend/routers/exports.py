import csv
import io
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse, Response
from sqlalchemy.orm import Session
from datetime import datetime, date
from backend.database import get_db
from backend.models.domain import Task, Habit, DailyReview, AnalyticsSnapshot
from backend.services.report_service import generate_daily_pdf, generate_weekly_pdf, generate_monthly_pdf

router = APIRouter(prefix="/exports", tags=["exports"])

@router.get("/csv/tasks")
def export_tasks_csv(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["ID", "Title", "Workspace ID", "Priority", "Status", "Due Date", "Is Recurring", "Recurrence Pattern"])
    
    for t in tasks:
        writer.writerow([
            t.id, 
            t.title, 
            t.workspace_id, 
            t.priority, 
            t.status.value if t.status else "", 
            t.due_date.isoformat() if t.due_date else "", 
            t.is_recurring, 
            t.recurrence_pattern
        ])
    
    response = StreamingResponse(iter([stream.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=tasks.csv"
    return response

@router.get("/csv/habits")
def export_habits_csv(db: Session = Depends(get_db)):
    habits = db.query(Habit).all()
    
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["ID", "Name", "Workspace ID", "Type", "Daily Goal", "Unit"])
    
    for h in habits:
        writer.writerow([
            h.id, 
            h.name, 
            h.workspace_id, 
            h.habit_type, 
            h.daily_goal, 
            h.unit
        ])
    
    response = StreamingResponse(iter([stream.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=habits.csv"
    return response

@router.get("/csv/reviews")
def export_reviews_csv(db: Session = Depends(get_db)):
    reviews = db.query(DailyReview).order_by(DailyReview.date.desc()).all()
    
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["Date", "Productivity Rating", "Mood", "Energy Level", "Stress Level", "Notes"])
    
    for r in reviews:
        writer.writerow([
            r.date.isoformat() if r.date else "", 
            r.productivity_rating, 
            r.mood, 
            r.energy_level, 
            r.stress_level, 
            r.notes
        ])
    
    response = StreamingResponse(iter([stream.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=reviews.csv"
    return response

@router.get("/csv/analytics")
def export_analytics_csv(db: Session = Depends(get_db)):
    snapshots = db.query(AnalyticsSnapshot).order_by(AnalyticsSnapshot.date.desc()).all()
    
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["Date", "Task Efficiency", "Habit Efficiency", "Productivity Score", "Delta", "Completed Tasks", "Missed Tasks", "Completed Habits", "Missed Habits", "Active Streaks", "Longest Streak"])
    
    for s in snapshots:
        writer.writerow([
            s.date.isoformat() if s.date else "",
            s.task_efficiency,
            s.habit_efficiency,
            s.productivity_score,
            s.productivity_delta,
            s.completed_tasks,
            s.missed_tasks,
            s.completed_habits,
            s.missed_habits,
            s.active_streaks,
            s.longest_streak
        ])
    
    response = StreamingResponse(iter([stream.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=analytics.csv"
    return response

@router.get("/pdf/daily")
def export_daily_pdf(target_date: date = None, db: Session = Depends(get_db)):
    if not target_date:
        target_date = datetime.utcnow().date()
    pdf_buffer = generate_daily_pdf(db, target_date)
    return Response(content=pdf_buffer.getvalue(), media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=daily_report_{target_date}.pdf"})

@router.get("/pdf/weekly")
def export_weekly_pdf(target_date: date = None, db: Session = Depends(get_db)):
    if not target_date:
        target_date = datetime.utcnow().date()
    pdf_buffer = generate_weekly_pdf(db, target_date)
    return Response(content=pdf_buffer.getvalue(), media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=weekly_report_{target_date}.pdf"})

@router.get("/pdf/monthly")
def export_monthly_pdf(target_date: date = None, db: Session = Depends(get_db)):
    if not target_date:
        target_date = datetime.utcnow().date()
    pdf_buffer = generate_monthly_pdf(db, target_date)
    return Response(content=pdf_buffer.getvalue(), media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=monthly_report_{target_date}.pdf"})

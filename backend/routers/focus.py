from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta, date

from backend.database import get_db
from backend.models.domain import FocusSession, Workspace

router = APIRouter(prefix="/focus", tags=["focus"])

class FocusSessionCreate(BaseModel):
    planned_minutes: int
    workspace_id: Optional[int] = None
    task_id: Optional[int] = None

class FocusSessionUpdate(BaseModel):
    actual_minutes: int
    status: str # "completed", "cancelled"

class FocusSessionResponse(BaseModel):
    id: int
    planned_minutes: int
    actual_minutes: Optional[int]
    status: str
    start_time: datetime
    end_time: Optional[datetime]
    workspace_id: Optional[int]
    task_id: Optional[int]

    class Config:
        orm_mode = True

class FocusAnalyticsResponse(BaseModel):
    today_minutes: int
    weekly_minutes: int
    monthly_minutes: int
    avg_session_length: int
    longest_session: int
    trend_data: List[dict] # {date: str, minutes: int}
    workspace_distribution: List[dict] # {name: str, minutes: int}
    planned_vs_actual: dict # {planned: int, actual: int}

@router.post("/", response_model=FocusSessionResponse)
def start_focus_session(data: FocusSessionCreate, db: Session = Depends(get_db)):
    session = FocusSession(
        planned_minutes=data.planned_minutes,
        workspace_id=data.workspace_id,
        task_id=data.task_id,
        start_time=datetime.utcnow(),
        status="active"
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session

@router.put("/{session_id}", response_model=FocusSessionResponse)
def update_focus_session(session_id: int, data: FocusSessionUpdate, db: Session = Depends(get_db)):
    session = db.query(FocusSession).filter(FocusSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Focus session not found")
        
    session.actual_minutes = data.actual_minutes
    session.status = data.status
    session.end_time = datetime.utcnow()
    
    db.commit()
    db.refresh(session)
    return session

@router.get("/analytics", response_model=FocusAnalyticsResponse)
def get_focus_analytics(db: Session = Depends(get_db)):
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=6)
    month_start = today_start - timedelta(days=29)
    
    # Completed sessions only for analytics
    sessions = db.query(FocusSession).filter(FocusSession.status == "completed").all()
    
    today_mins = sum(s.actual_minutes for s in sessions if s.start_time >= today_start and s.actual_minutes)
    weekly_mins = sum(s.actual_minutes for s in sessions if s.start_time >= week_start and s.actual_minutes)
    monthly_mins = sum(s.actual_minutes for s in sessions if s.start_time >= month_start and s.actual_minutes)
    
    avg_len = sum(s.actual_minutes for s in sessions if s.actual_minutes) / len(sessions) if sessions else 0
    longest = max((s.actual_minutes for s in sessions if s.actual_minutes), default=0)
    
    # Trend Data (Last 7 days)
    trend_dict = {}
    for i in range(7):
        d = (today_start - timedelta(days=i)).date().isoformat()
        trend_dict[d] = 0
        
    for s in sessions:
        if s.start_time >= week_start and s.actual_minutes:
            d = s.start_time.date().isoformat()
            if d in trend_dict:
                trend_dict[d] += s.actual_minutes
                
    trend_data = [{"date": k, "minutes": v} for k, v in sorted(trend_dict.items())]
    
    # Workspace distribution (All time)
    ws_dict = {}
    workspaces = db.query(Workspace).all()
    ws_name_map = {w.id: w.name for w in workspaces}
    
    for s in sessions:
        if s.actual_minutes:
            name = ws_name_map.get(s.workspace_id, "Uncategorized")
            ws_dict[name] = ws_dict.get(name, 0) + s.actual_minutes
            
    ws_dist = [{"name": k, "minutes": v} for k, v in ws_dict.items()]
    
    # Planned vs Actual (All time)
    total_planned = sum(s.planned_minutes for s in sessions)
    total_actual = sum(s.actual_minutes or 0 for s in sessions)
    
    return FocusAnalyticsResponse(
        today_minutes=today_mins,
        weekly_minutes=weekly_mins,
        monthly_minutes=monthly_mins,
        avg_session_length=int(avg_len),
        longest_session=longest,
        trend_data=trend_data,
        workspace_distribution=ws_dist,
        planned_vs_actual={"planned": total_planned, "actual": total_actual}
    )

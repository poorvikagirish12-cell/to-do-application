from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.domain import AnalyticsSnapshot, DailyReview, HabitLog, TaskLog, WorkspaceSnapshot, Workspace
from backend.services.insight_service import generate_insights
from datetime import datetime, timedelta
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/analytics", tags=["analytics"])

class DashboardResponse(BaseModel):
    productivity_score: float
    task_efficiency: float
    habit_efficiency: float
    current_streak: int
    best_workspace: Optional[str]

class AnalyticsSnapshotResponse(BaseModel):
    date: str
    task_efficiency: float
    habit_efficiency: float
    productivity_score: float
    productivity_delta: float
    completed_tasks: int
    missed_tasks: int
    completed_habits: int
    missed_habits: int
    active_streaks: int
    longest_streak: int
    
    class Config:
        orm_mode = True

class WorkspaceSnapshotResponse(BaseModel):
    date: str
    workspace_id: int
    workspace_name: str
    task_efficiency: float
    habit_efficiency: float
    overall_score: float

@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(db: Session = Depends(get_db)):
    # Get the latest snapshot
    snapshot = db.query(AnalyticsSnapshot).order_by(AnalyticsSnapshot.date.desc()).first()
    if not snapshot:
        return DashboardResponse(
            productivity_score=0.0,
            task_efficiency=0.0,
            habit_efficiency=0.0,
            current_streak=0,
            best_workspace=None
        )
        
    # Get the best workspace for that date
    best_ws_snapshot = db.query(WorkspaceSnapshot).filter(
        WorkspaceSnapshot.date == snapshot.date
    ).order_by(WorkspaceSnapshot.overall_score.desc()).first()
    
    best_workspace_name = None
    if best_ws_snapshot:
        ws = db.query(Workspace).filter(Workspace.id == best_ws_snapshot.workspace_id).first()
        if ws:
            best_workspace_name = ws.name
            
    return DashboardResponse(
        productivity_score=snapshot.productivity_score,
        task_efficiency=snapshot.task_efficiency,
        habit_efficiency=snapshot.habit_efficiency,
        current_streak=snapshot.active_streaks, # simplified to active streaks
        best_workspace=best_workspace_name
    )

@router.get("/daily", response_model=List[AnalyticsSnapshotResponse])
def get_daily(limit: int = 1, db: Session = Depends(get_db)):
    snapshots = db.query(AnalyticsSnapshot).order_by(AnalyticsSnapshot.date.desc()).limit(limit).all()
    # Pydantic will convert Date objects to strings
    return snapshots

@router.get("/weekly", response_model=List[AnalyticsSnapshotResponse])
def get_weekly(db: Session = Depends(get_db)):
    return get_daily(limit=7, db=db)

@router.get("/monthly", response_model=List[AnalyticsSnapshotResponse])
def get_monthly(db: Session = Depends(get_db)):
    return get_daily(limit=30, db=db)

@router.get("/workspaces", response_model=List[WorkspaceSnapshotResponse])
def get_workspaces(days: int = 7, db: Session = Depends(get_db)):
    target_date = datetime.utcnow().date() - timedelta(days=days)
    snapshots = db.query(WorkspaceSnapshot, Workspace.name).join(
        Workspace, WorkspaceSnapshot.workspace_id == Workspace.id
    ).filter(
        WorkspaceSnapshot.date >= target_date
    ).order_by(WorkspaceSnapshot.date.desc()).all()
    
    results = []
    for snap, name in snapshots:
        results.append(WorkspaceSnapshotResponse(
            date=str(snap.date),
            workspace_id=snap.workspace_id,
            workspace_name=name,
            task_efficiency=snap.task_efficiency,
            habit_efficiency=snap.habit_efficiency,
            overall_score=snap.overall_score
        ))
    return results

@router.get("/insights")
def get_ai_insights(db: Session = Depends(get_db)):
    return generate_insights(db)

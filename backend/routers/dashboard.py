from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.schemas.domain import DashboardSummary
from backend.repositories import task_repo, habit_repo, workspace_repo

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/", response_model=DashboardSummary)
def get_dashboard_summary(db: Session = Depends(get_db)):
    # Calculate summary based on current DB state
    tasks = task_repo.get_multi(db, limit=1000)
    workspaces = workspace_repo.get_multi(db, limit=100)
    
    # Mocked calculations for MVP Dashboard API
    completed_tasks = sum(1 for t in tasks if t.status == "completed")
    productivity_score = 82.0 # Placeholder for Sprint 1
    
    return DashboardSummary(
        productivity_score=productivity_score,
        today_tasks=len(tasks),
        completed_tasks=completed_tasks,
        active_streaks=4, # Placeholder
        focus_hours_today=3.5, # Placeholder
        workspace_summary=[{"name": w.name, "id": w.id} for w in workspaces]
    )

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.schemas.domain import Task, TaskCreate, TaskUpdate
from backend.models.domain import TaskStatus, TaskLog as TaskLogModel
from backend.repositories import task_repo
from backend.services.notification_service import schedule_task_notifications, reschedule_task_notifications

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.get("/", response_model=List[Task])
def read_tasks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return task_repo.get_multi(db, skip=skip, limit=limit)

@router.post("/", response_model=Task)
def create_task(task_in: TaskCreate, db: Session = Depends(get_db)):
    task = task_repo.create(db, obj_in=task_in)
    schedule_task_notifications(db, task)
    return task

@router.get("/{task_id}", response_model=Task)
def read_task(task_id: int, db: Session = Depends(get_db)):
    task = task_repo.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.put("/{task_id}", response_model=Task)
def update_task(task_id: int, task_in: TaskUpdate, db: Session = Depends(get_db)):
    task = task_repo.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    updated_task = task_repo.update(db, db_obj=task, obj_in=task_in)
    reschedule_task_notifications(db, updated_task)
    return updated_task

@router.delete("/{task_id}", response_model=Task)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = task_repo.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task_repo.remove(db, id=task_id)

def _update_task_status(task_id: int, status: TaskStatus, db: Session):
    task = task_repo.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task.status = status
    db.add(task)
    
    log = TaskLogModel(task_id=task.id, status_changed_to=status)
    db.add(log)
    
    db.commit()
    db.refresh(task)
    return task

@router.post("/{task_id}/complete", response_model=Task)
def complete_task(task_id: int, db: Session = Depends(get_db)):
    return _update_task_status(task_id, TaskStatus.COMPLETED, db)

@router.post("/{task_id}/partial", response_model=Task)
def partial_task(task_id: int, db: Session = Depends(get_db)):
    return _update_task_status(task_id, TaskStatus.PARTIALLY_COMPLETED, db)

@router.post("/{task_id}/miss", response_model=Task)
def miss_task(task_id: int, db: Session = Depends(get_db)):
    return _update_task_status(task_id, TaskStatus.MISSED, db)

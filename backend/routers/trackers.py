from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.schemas.domain import Tracker, TrackerCreate, TrackerUpdate
from backend.repositories import tracker_repo

router = APIRouter(prefix="/trackers", tags=["trackers"])

@router.get("/", response_model=List[Tracker])
def read_trackers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return tracker_repo.get_multi(db, skip=skip, limit=limit)

@router.post("/", response_model=Tracker)
def create_tracker(tracker_in: TrackerCreate, db: Session = Depends(get_db)):
    return tracker_repo.create(db, obj_in=tracker_in)

@router.get("/{tracker_id}", response_model=Tracker)
def read_tracker(tracker_id: int, db: Session = Depends(get_db)):
    tracker = tracker_repo.get(db, id=tracker_id)
    if not tracker:
        raise HTTPException(status_code=404, detail="Tracker not found")
    return tracker

@router.put("/{tracker_id}", response_model=Tracker)
def update_tracker(tracker_id: int, tracker_in: TrackerUpdate, db: Session = Depends(get_db)):
    tracker = tracker_repo.get(db, id=tracker_id)
    if not tracker:
        raise HTTPException(status_code=404, detail="Tracker not found")
    return tracker_repo.update(db, db_obj=tracker, obj_in=tracker_in)

@router.delete("/{tracker_id}", response_model=Tracker)
def delete_tracker(tracker_id: int, db: Session = Depends(get_db)):
    tracker = tracker_repo.get(db, id=tracker_id)
    if not tracker:
        raise HTTPException(status_code=404, detail="Tracker not found")
    return tracker_repo.remove(db, id=tracker_id)

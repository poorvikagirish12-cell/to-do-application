from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date as date_type
from typing import Optional, List
from pydantic import BaseModel

from backend.database import get_db
from backend.models.domain import DailyReview

router = APIRouter(prefix="/reviews", tags=["reviews"])

class DailyReviewUpdate(BaseModel):
    productivity_rating: Optional[int] = None
    mood: Optional[int] = None
    energy_level: Optional[int] = None
    stress_level: Optional[int] = None
    notes: Optional[str] = None

class DailyReviewResponse(BaseModel):
    date: date_type
    productivity_rating: Optional[int]
    mood: Optional[int]
    energy_level: Optional[int]
    stress_level: Optional[int]
    notes: Optional[str]

    class Config:
        orm_mode = True

@router.get("/{target_date}", response_model=DailyReviewResponse)
def get_review(target_date: date_type, db: Session = Depends(get_db)):
    review = db.query(DailyReview).filter(DailyReview.date == target_date).first()
    if not review:
        # If it doesn't exist, we can create an empty one for them
        review = DailyReview(date=target_date)
        db.add(review)
        db.commit()
        db.refresh(review)
    return review

@router.put("/{target_date}", response_model=DailyReviewResponse)
def update_review(target_date: date_type, data: DailyReviewUpdate, db: Session = Depends(get_db)):
    review = db.query(DailyReview).filter(DailyReview.date == target_date).first()
    if not review:
        review = DailyReview(date=target_date)
        db.add(review)
    
    if data.productivity_rating is not None:
        review.productivity_rating = data.productivity_rating
    if data.mood is not None:
        review.mood = data.mood
    if data.energy_level is not None:
        review.energy_level = data.energy_level
    if data.stress_level is not None:
        review.stress_level = data.stress_level
    if data.notes is not None:
        review.notes = data.notes
        
    db.commit()
    db.refresh(review)
    return review

@router.get("/", response_model=List[DailyReviewResponse])
def get_recent_reviews(limit: int = 7, db: Session = Depends(get_db)):
    reviews = db.query(DailyReview).order_by(DailyReview.date.desc()).limit(limit).all()
    return reviews

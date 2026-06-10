from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.core.config import settings as app_settings
from pydantic import BaseModel
import shutil
import os
from typing import Optional
from datetime import datetime
from backend.database import get_db, db_path
from backend.models.domain import UserSettings as UserSettingsModel
from backend.services.telegram_service import send_telegram

router = APIRouter(prefix="/settings", tags=["settings"])

class UserSettingsSchema(BaseModel):
    user_name: str
    phone_number: Optional[str]
    theme: str
    notification_preferences: str
    priority_critical_weight: int
    priority_high_weight: int
    priority_medium_weight: int
    priority_low_weight: int
    telegram_enabled: bool
    telegram_chat_id: Optional[str]
    has_telegram_token: bool = False

    class Config:
        orm_mode = True

class UserSettingsUpdate(BaseModel):
    user_name: Optional[str]
    phone_number: Optional[str]
    theme: Optional[str]
    notification_preferences: Optional[str]
    priority_critical_weight: Optional[int]
    priority_high_weight: Optional[int] = None
    priority_medium_weight: Optional[int] = None
    priority_low_weight: Optional[int] = None
    telegram_enabled: Optional[bool] = None
    telegram_chat_id: Optional[str] = None

@router.get("/", response_model=UserSettingsSchema)
def get_settings(db: Session = Depends(get_db)):
    settings = db.query(UserSettingsModel).first()
    if not settings:
        settings = UserSettingsModel()
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    settings_dict = {c.name: getattr(settings, c.name) for c in settings.__table__.columns}
    settings_dict["has_telegram_token"] = bool(app_settings.telegram_bot_token)
    return settings_dict

@router.put("/", response_model=UserSettingsSchema)
def update_settings(settings_in: UserSettingsUpdate, db: Session = Depends(get_db)):
    settings = db.query(UserSettingsModel).first()
    if not settings:
        settings = UserSettingsModel()
        db.add(settings)
    
    update_data = settings_in.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(settings, key, value)
        
    db.commit()
    db.refresh(settings)
    
    settings_dict = {c.name: getattr(settings, c.name) for c in settings.__table__.columns}
    settings_dict["has_telegram_token"] = bool(app_settings.telegram_bot_token)
    return settings_dict

@router.post("/backup")
def backup_database():
    try:
        backup_dir = os.path.expanduser("~/Documents/TaskFlowAI_Backups")
        os.makedirs(backup_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(backup_dir, f"taskflow_backup_{timestamp}.db")
        
        shutil.copy2(str(db_path), backup_file)
        
        return {"status": "success", "message": f"Backup created successfully at {backup_file}", "path": backup_file}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Backup failed: {str(e)}")

class TelegramTestRequest(BaseModel):
    chat_id: str

@router.post("/test-telegram")
def test_telegram(req: TelegramTestRequest):
    success = send_telegram(req.chat_id, "✅ TaskFlow AI Telegram integration is working.")
    if success:
        return {"success": True}
    return {"success": False, "message": "Failed to send message. Check Bot Token in .env and Chat ID."}

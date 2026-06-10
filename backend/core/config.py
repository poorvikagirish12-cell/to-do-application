from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    app_name: str = "TaskFlow AI"
    app_version: str = "1.0.0"
    environment: str = "development"
    database_url: str = "sqlite:///./taskflow.db"
    log_level: str = "INFO"
    telegram_bot_token: Optional[str] = None

    class Config:
        env_file = ".env"

settings = Settings()

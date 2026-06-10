import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Determine AppData path for persistence
if os.name == 'nt':
    app_data_dir = Path(os.environ.get('APPDATA', os.path.expanduser('~'))) / 'TaskFlowAI'
else:
    app_data_dir = Path(os.path.expanduser('~')) / '.config' / 'TaskFlowAI'

app_data_dir.mkdir(parents=True, exist_ok=True)
db_path = app_data_dir / "taskflow.db"

DATABASE_URL = f"sqlite:///{db_path}"

# create_engine needs connect_args={"check_same_thread": False} for SQLite in FastAPI
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

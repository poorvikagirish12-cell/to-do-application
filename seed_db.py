import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.database import SessionLocal
from backend.models.domain import Workspace, UserSettings

def seed_data():
    db = SessionLocal()
    
    # Check if data already exists
    if db.query(Workspace).first():
        print("Database already seeded.")
        return

    workspaces = [
        Workspace(name="Personal", icon="user", color="#3b82f6"),
        Workspace(name="Study", icon="book", color="#10b981"),
        Workspace(name="Fitness", icon="activity", color="#ef4444"),
        Workspace(name="Projects", icon="folder", color="#f59e0b")
    ]
    
    db.add_all(workspaces)
    
    settings = UserSettings(
        user_name="User",
        theme="dark",
        notification_preferences="desktop",
        priority_critical_weight=10,
        priority_high_weight=7,
        priority_medium_weight=5,
        priority_low_weight=3
    )
    
    db.add(settings)
    db.commit()
    print("Database seeded successfully.")
    
if __name__ == "__main__":
    seed_data()

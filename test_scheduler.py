import time
import requests
from datetime import datetime, timedelta, timezone

BASE_URL = "http://127.0.0.1:8000"

def create_task(title: str, reminder_delta_seconds: int):
    # Calculate time in UTC as required by backend (scheduler is UTC)
    reminder_time = datetime.now(timezone.utc) + timedelta(seconds=reminder_delta_seconds)
    
    payload = {
        "title": title,
        "description": f"Test task: {title}",
        "workspace_id": 2, # Study
        "priority": "high",
        "reminder_time": reminder_time.isoformat()
    }
    
    print(f"Creating task '{title}' with reminder at {reminder_time.isoformat()}...")
    res = requests.post(f"{BASE_URL}/tasks/", json=payload)
    if res.status_code == 200:
        task = res.json()
        print(f"Task created successfully! ID: {task['id']}")
        return task
    else:
        print(f"Failed to create task: {res.text}")
        return None

def complete_task(task_id: int):
    print(f"\nCompleting task {task_id}...")
    res = requests.post(f"{BASE_URL}/tasks/{task_id}/complete")
    if res.status_code == 200:
        print(f"Task {task_id} marked as completed.")
        return res.json()
    else:
        print(f"Failed to complete task: {res.text}")
        return None

def main():
    print("Running Sprint 4 Success Test...")
    
    # Wait to ensure FastAPI is up
    for _ in range(5):
        try:
            requests.get(BASE_URL)
            break
        except Exception:
            time.sleep(1)
    
    # 1. Create a task 1 minute from now
    task1 = create_task("Study React", 65)
    
    # 2. Create past reminder
    task2 = create_task("Past Reminder Test", -300) # 5 mins ago
    
    # 3. Create multiple close reminders
    task3 = create_task("Exercise", 70)
    task4 = create_task("Read Book", 75)
    
    print("\nTasks created. Now waiting 80 seconds for scheduler to process notifications...")
    print("You should see native windows notifications pop up.")
    
    # Wait for the scheduler to trigger (it runs every minute)
    time.sleep(80)
    
    if task1:
        complete_task(task1['id'])
    if task2:
        complete_task(task2['id'])

    print("\nCheck database for task_logs and notifications status.")

if __name__ == "__main__":
    main()

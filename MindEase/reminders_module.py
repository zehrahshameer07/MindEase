# reminders_module.py
import json, os
from datetime import datetime, timedelta

def add_reminder(iso_time, message, path):
    reminders = load_reminders(path)
    reminders.append({"time":iso_time, "message":message})
    save_reminders(reminders, path)

def load_reminders(path):
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_reminders(reminders, path):
    if not os.path.exists(os.path.dirname(path)):
        os.makedirs(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(reminders, f, indent=2)

def due_reminders(path, window_minutes=10):
    now = datetime.now()
    due=[]
    for r in load_reminders(path):
        try:
            t = datetime.fromisoformat(r["time"])
            if now <= t <= now + timedelta(minutes=window_minutes):
                due.append(r)
        except:
            continue
    return due

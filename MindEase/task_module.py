# task_module.py
import json, os, uuid
from datetime import date, datetime, timedelta

PRIORITY_ORDER = {"High":1, "Medium":2, "Low":3}

def load_tasks(path):
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_tasks(tasks, path):
    if not os.path.exists(os.path.dirname(path)):
        os.makedirs(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)

def add_task(title, priority, habit, path):
    tasks = load_tasks(path)
    task = {"id": str(uuid.uuid4()), "title":title, "priority":priority, "completed":False, "habit":bool(habit), "completions":[]}
    tasks.append(task)
    save_tasks(tasks, path)
    return task

def mark_task_complete(task_id, path):
    tasks = load_tasks(path)
    for t in tasks:
        if t['id'] == task_id:
            t['completed'] = True
            t.setdefault('completions', []).append(datetime.now().strftime("%Y-%m-%d"))
    save_tasks(tasks, path)

def delete_task(task_id, path):
    tasks = load_tasks(path)
    tasks = [t for t in tasks if t['id'] != task_id]
    save_tasks(tasks, path)

def sort_tasks_by_priority(tasks):
    return sorted(tasks, key=lambda x: PRIORITY_ORDER.get(x.get('priority','Low'), 99))

def add_habit_completion(task_id, path):
    # mark habit completion (adds today's date)
    tasks = load_tasks(path)
    today = date.today().isoformat()
    for t in tasks:
        if t['id'] == task_id and t.get('habit'):
            t.setdefault('completions',[])
            if today not in t['completions']:
                t['completions'].append(today)
    save_tasks(tasks, path)

def habit_streak(task, path=None):
    # compute consecutive days up to today from completions list
    comps = task.get('completions',[])
    if not comps:
        return 0
    dates = set(comps)
    streak = 0
    d = date.today()
    while d.isoformat() in dates:
        streak += 1
        d = d - timedelta(days=1)
    return streak

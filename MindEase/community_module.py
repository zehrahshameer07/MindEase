# community_module.py
import csv, os

def post_message(text, csvpath):
    if not os.path.exists(os.path.dirname(csvpath)):
        os.makedirs(os.path.dirname(csvpath))
    exists = os.path.exists(csvpath)
    with open(csvpath, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(["timestamp","message"])
        writer.writerow([__import__("datetime").datetime.now().isoformat(), text])

def load_messages(csvpath, limit=200):
    if not os.path.exists(csvpath):
        return []
    msgs=[]
    try:
        with open(csvpath, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                msgs.append(r.get("message",""))
    except:
        pass
    return msgs

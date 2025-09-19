# mood_module.py
import os, csv
from datetime import datetime, timedelta, date
import pandas as pd

AVAILABLE_MOODS = ["happy", "neutral", "sad", "anxious", "angry", "tired", "motivated"]

def ensure_mood_file(path):
    if not os.path.exists(os.path.dirname(path)):
        os.makedirs(os.path.dirname(path))
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp","mood","note","sentiment"])

def log_mood(mood, note, path):
    from journal_module import basic_sentiment  # local fallback
    ensure_mood_file(path)
    ts = datetime.now().isoformat()
    sentiment = simple_sentiment(note)
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([ts, mood, note.replace("\n"," "), sentiment])

def load_moods(path):
    try:
        df = pd.read_csv(path, parse_dates=["timestamp"])
        return df
    except Exception:
        return pd.DataFrame(columns=["timestamp","mood","note","sentiment"])

def mood_trend_df(path):
    df = load_moods(path)
    if df.empty:
        return pd.DataFrame()
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    grouped = df.groupby(['date','mood']).size().unstack(fill_value=0)
    return grouped

def mood_counts_last_n_days(path, n=7):
    df = load_moods(path)
    if df.empty:
        return pd.Series(dtype=int)
    cutoff = pd.Timestamp.now() - pd.Timedelta(days=n)
    recent = df[pd.to_datetime(df['timestamp']) >= cutoff]
    return recent['mood'].value_counts()

def mood_streak_days(path):
    df = load_moods(path)
    if df.empty:
        return 0
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    dates = sorted(df['date'].unique(), reverse=True)
    streak = 0
    today = date.today()
    current = today
    for d in dates:
        if d == current:
            streak += 1
            current = current - timedelta(days=1)
        elif d < current:
            break
    return streak

def weekly_monthly_summary(path):
    df = load_moods(path)
    res = {"weekly_summary_text":"No data","monthly_summary_text":"No data"}
    if df is None or df.empty:
        return res
    # weekly
    now = pd.Timestamp.now()
    week_cut = now - pd.Timedelta(days=7)
    month_cut = now - pd.Timedelta(days=30)
    week = df[pd.to_datetime(df['timestamp']) >= week_cut]
    month = df[pd.to_datetime(df['timestamp']) >= month_cut]
    def mk_summary(subdf, period):
        if subdf.empty:
            return f"No entries in last {period}."
        counts = subdf['mood'].value_counts()
        top = counts.idxmax()
        return f"In the last {period} you logged {len(subdf)} entries. Most frequent mood: {top} ({counts[top]} times)."
    res["weekly_summary_text"] = mk_summary(week, "7 days")
    res["monthly_summary_text"] = mk_summary(month, "30 days")
    return res

def get_prompt_of_day():
    prompts = [
        "What is one small thing you're grateful for today?",
        "Name one accomplishment (big or small) from today.",
        "What made you smile in the last 24 hours?",
        "Write about a challenge and one lesson you learned."
    ]
    idx = datetime.now().day % len(prompts)
    return prompts[idx]

# sentiment: try TextBlob, else naive
def simple_sentiment(text):
    text = (text or "").strip()
    if not text:
        return 0.0
    try:
        from textblob import TextBlob
        polarity = TextBlob(text).sentiment.polarity  # [-1,1]
        return float(polarity)
    except Exception:
        # naive approach: count positive/negative words
        pos = set(["good","happy","grateful","love","great","better","well","ok","calm"])
        neg = set(["sad","bad","anxious","angry","hate","terrible","stressed","depressed"])
        words = [w.strip(".,!?;:()\"'").lower() for w in text.split()]
        score = sum([1 for w in words if w in pos]) - sum([1 for w in words if w in neg])
        # normalize
        return max(-1.0, min(1.0, score / max(1, len(words)/3)))

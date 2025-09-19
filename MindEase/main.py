# main.py
import streamlit as st
import os
from datetime import datetime
import pandas as pd
import io
import matplotlib.pyplot as plt

from mood_module import (
    AVAILABLE_MOODS, ensure_mood_file, log_mood, load_moods,
    mood_trend_df, mood_counts_last_n_days, mood_streak_days,
    weekly_monthly_summary, get_prompt_of_day, simple_sentiment
)
from journal_module import save_journal_entry, recursive_search_journals, list_journal_entries, generate_wordcloud_image
from quote_module import (
    load_quotes, get_random_quote, get_sorted_quotes_by_positivity,
    save_favorite_quote, load_favorites, generate_affirmation, quote_of_the_day
)
from task_module import (
    load_tasks, add_task, mark_task_complete, delete_task, sort_tasks_by_priority,
    add_habit_completion, habit_streak
)
from media_module import load_music_links, get_music_by_category, load_images
from community_module import post_message, load_messages
from reminders_module import add_reminder, load_reminders, due_reminders

# -------------------- Setup Directories --------------------
BASE_DIR = os.path.dirname(__file__)
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
if not os.path.exists(ASSETS_DIR):
    os.makedirs(ASSETS_DIR)

# ensure files/dirs exist
ensure_mood_file(os.path.join(ASSETS_DIR, "mood_data.csv"))
if not os.path.exists(os.path.join(ASSETS_DIR, "journal_entries")):
    os.makedirs(os.path.join(ASSETS_DIR, "journal_entries"))
if not os.path.exists(os.path.join(ASSETS_DIR, "tasks.json")):
    with open(os.path.join(ASSETS_DIR, "tasks.json"), "w") as f:
        f.write("[]")

# -------------------- Streamlit Config --------------------
st.set_page_config(page_title="MindEase", layout="wide")
st.title("🌿 MindEase — Mental Health & Wellness Assistant (Enhanced)")

# session state toggle for safe rerun
if "refresh" not in st.session_state:
    st.session_state.refresh = False

# -------------------- Sidebar Menu --------------------
menu = st.sidebar.radio("Navigate", [
    "🌈 Mood Tracker",
    "💬 Chatbot & Suggestions",
    "📖 Journal",
    "🎵 Relaxing Media",
    "🌟 Quotes & Affirmations",
    "📌 To-Do & Habits",
    "📊 Analytics",
    "🤝 Community Board",
    "🔔 Reminders",
    "⚙️ Settings"
])

# ----------------- Mood Tracker -----------------
if menu == "🌈 Mood Tracker":
    st.header("🌈 Mood Tracker")
    st.markdown("Log your mood, add a note, and view trends and streaks.")
    col1, col2 = st.columns([2,1])
    with col1:
        mood = st.selectbox("How are you feeling right now?", AVAILABLE_MOODS)
        note = st.text_area("Add a short note (optional)", height=120)
        if st.button("Log Mood"):
            log_mood(mood, note, os.path.join(ASSETS_DIR, "mood_data.csv"))
            st.success("Mood logged — nice work! ✨")
            st.session_state.refresh = not st.session_state.refresh
    with col2:
        df = load_moods(os.path.join(ASSETS_DIR, "mood_data.csv"))
        if df is None or df.empty:
            st.info("No mood data yet — log your first mood!")
        else:
            st.write("Recent entries:")
            st.dataframe(df.tail(8).reset_index(drop=True))

    # feedback & streaks
    feedback = weekly_monthly_summary(os.path.join(ASSETS_DIR, "mood_data.csv"))
    if feedback:
        st.subheader("Summary")
        st.write(feedback.get("weekly_summary_text",""))
        st.write(feedback.get("monthly_summary_text",""))

    streak = mood_streak_days(os.path.join(ASSETS_DIR, "mood_data.csv"))
    st.write(f"🔥 Current mood logging streak: **{streak}** days")

    # prompt of the day
    st.markdown("### Prompt of the day")
    st.info(get_prompt_of_day())

# ----------------- Chatbot & Suggestions -----------------
elif menu == "💬 Chatbot & Suggestions":
    st.header("💬 Stress Relief Chatbot & Suggestions")
    st.markdown("Choose a mood and get tailored suggestions.")
    mood = st.selectbox("Select mood", AVAILABLE_MOODS)
    if st.button("Get Suggestions"):
        if mood == "sad":
            st.subheader("Journaling & Motivation")
            st.write("- Try writing 3 things you're grateful for.")
            q = get_random_quote(os.path.join(ASSETS_DIR, "quotes.csv"), category="positivity")
            if q:
                st.markdown(f"> _{q['quote']}_ — *{q.get('author','')}*")
                if st.button("Save quote to favorites"):
                    save_favorite_quote(q, os.path.join(ASSETS_DIR, "favorites_quotes.csv"))
                    st.success("Saved to favorites.")
        elif mood == "anxious":
            st.subheader("Relaxation Music")
            st.write("- Try a calm playlist:")
            music = get_music_by_category(os.path.join(ASSETS_DIR, "music_links.csv"), category="calm")
            for m in music[:6]:
                st.write(f"- [{m.get('title','')}]({m.get('url','')})")
        elif mood == "angry":
            st.subheader("Physical Activity")
            st.write("- Try 5–10 min of brisk exercise or a quick walk. Put on an upbeat song and move.")
        else:
            st.subheader("General Self-care")
            st.write("- Short walk, hydrate, reach out to a friend, or do a quick stretch.")

    st.markdown("### Mini activities")
    if st.button("Give me a quick riddle / joke"):
        import random
        items = ["Why did the scarecrow win an award? Because he was outstanding in his field.", 
                 "Riddle: What has keys but can't open doors? A piano."]
        st.success(random.choice(items))

# ----------------- Journal -----------------
elif menu == "📖 Journal":
    st.header("📖 Smart Journal")
    st.markdown("Write reflections. We save entries with sentiment. You can search recursively and generate a word cloud.")
    entry = st.text_area("Write your journal entry:", height=220)
    assoc_mood = st.selectbox("Associated mood (optional):", [""] + AVAILABLE_MOODS)
    if st.button("Save Entry"):
        if entry.strip():
            saved = save_journal_entry(entry, assoc_mood, os.path.join(ASSETS_DIR, "journal_entries"))
            st.success(f"Saved as {os.path.basename(saved)}")
            st.session_state.refresh = not st.session_state.refresh
        else:
            st.error("Write something first.")

    st.markdown("#### Search journal entries")
    kw = st.text_input("Keyword to search (case-insensitive):")
    if st.button("Search"):
        matches = recursive_search_journals(os.path.join(ASSETS_DIR, "journal_entries"), kw)
        st.write(f"Found {len(matches)} matches.")
        for m in matches[:50]:
            st.markdown(f"**{os.path.basename(m['file'])}** — ...{m['snippet']}...")

    st.markdown("#### Word cloud (from all journal entries)")
    if st.button("Generate Word Cloud"):
        img = generate_wordcloud_image(os.path.join(ASSETS_DIR, "journal_entries"))
        if img:
            st.image(img)
        else:
            st.info("No journal text found yet for word cloud.")

# ----------------- Relaxing Media -----------------
elif menu == "🎵 Relaxing Media":
    st.header("🎵 Relaxing Music, Nature Sounds & Wallpapers")
    st.markdown("Pick a category and open links or view calming images.")
    categories = ["calm", "sleep", "nature", "focus"]
    cat = st.selectbox("Category", categories)
    music = get_music_by_category(os.path.join(ASSETS_DIR, "music_links.csv"), category=cat)
    if music:
        st.write("Media links:")
        for m in music:
            st.write(f"- [{m.get('title','')}]({m.get('url','')})")
    imgs = load_images(os.path.join(ASSETS_DIR, "images"))
    if imgs:
        st.write("Sample calming wallpapers:")
        for im in imgs[:6]:
            st.image(im, width=200)

# ----------------- Quotes & Affirmations -----------------
elif menu == "🌟 Quotes & Affirmations":
    st.header("🌟 Quotes, Affirmations & Favorites")
    if st.button("Quote of the Day"):
        q = quote_of_the_day(os.path.join(ASSETS_DIR, "quotes.csv"))
        if q:
            st.write(f"**{q.get('quote','')}** — {q.get('author','')}")
    if st.button("Random Affirmation"):
        st.success(generate_affirmation())

    st.markdown("Top positive quotes:")
    sorted_q = get_sorted_quotes_by_positivity(os.path.join(ASSETS_DIR, "quotes.csv"))
    for s in sorted_q[:6]:
        st.write(f"- {s.get('quote','')} — {s.get('author','')} (score: {s.get('positivity',0)})")

    st.markdown("Favorites:")
    favs = load_favorites(os.path.join(ASSETS_DIR, "favorites_quotes.csv"))
    for f in favs:
        st.write(f"- {f.get('quote','')} — {f.get('author','')}")

# ----------------- To-Do & Habits -----------------
elif menu == "📌 To-Do & Habits":
    st.header("📌 To-Do List & Habits")
    tasks = load_tasks(os.path.join(ASSETS_DIR, "tasks.json"))

    # Ensure unique IDs
    for i, t in enumerate(tasks):
        if "id" not in t:
            t["id"] = f"task_{i}"

    title = st.text_input("New task title")
    priority = st.selectbox("Priority", ["High","Medium","Low"])
    is_habit = st.checkbox("Mark as daily habit (track streaks)")
    if st.button("Add Task"):
        if title.strip():
            add_task(title.strip(), priority, is_habit, os.path.join(ASSETS_DIR, "tasks.json"))
            st.success("Task added.")
            st.session_state.refresh = not st.session_state.refresh
        else:
            st.error("Enter a title.")

    if tasks:
        st.write("Your tasks (sorted):")
        tasks_sorted = sort_tasks_by_priority(tasks)
        for t in tasks_sorted:
            cols = st.columns([6,1,1])
            cols[0].write(f"- {t.get('title','No Title')} (Priority: {t.get('priority','N/A')})")

            if cols[1].button("Done", key="done_" + t["id"]):
                mark_task_complete(t["id"], os.path.join(ASSETS_DIR, "tasks.json"))
                st.session_state.refresh = not st.session_state.refresh
            if cols[2].button("Del", key="del_" + t["id"]):
                delete_task(t["id"], os.path.join(ASSETS_DIR, "tasks.json"))
                st.session_state.refresh = not st.session_state.refresh

    else:
        st.info("No tasks yet. Add some!")

    st.markdown("#### Habit streaks")
    for t in tasks:
        if t.get("habit"):
            streak = habit_streak(t, os.path.join(ASSETS_DIR, "tasks.json"))
            st.write(f"- {t.get('title','No Title')} — current streak: **{streak}** days")

# ----------------- Analytics -----------------
elif menu == "📊 Analytics":
    st.header("📊 Analytics & Reports")
    df = load_moods(os.path.join(ASSETS_DIR, "mood_data.csv"))
    if df is None or df.empty:
        st.info("Log moods to see analytics.")
    else:
        counts = df['mood'].value_counts()
        st.subheader("Mood frequency (bar)")
        st.bar_chart(counts)

        trend = mood_trend_df(os.path.join(ASSETS_DIR, "mood_data.csv"))
        st.subheader("Mood trend over time")
        if not trend.empty:
            st.line_chart(trend)

        st.markdown("#### Export weekly summary (text file)")
        summary = weekly_monthly_summary(os.path.join(ASSETS_DIR, "mood_data.csv"))
        st.text_area("Weekly summary", value=summary.get("weekly_summary_text",""), height=150)
        b = summary.get("weekly_summary_text","").encode("utf-8")
        st.download_button("Download weekly summary (.txt)", data=b, file_name="weekly_summary.txt")

# ----------------- Community -----------------
elif menu == "🤝 Community Board":
    st.header("🤝 Anonymous Positivity Board")
    msg = st.text_input("Share a positive message (it will be anonymous):")
    if st.button("Post"):
        if msg.strip():
            post_message(msg, os.path.join(ASSETS_DIR, "community.csv"))
            st.success("Posted. Thank you for spreading positivity!")
            st.session_state.refresh = not st.session_state.refresh
        else:
            st.error("Write a short message first.")
    st.markdown("Recent messages:")
    msgs = load_messages(os.path.join(ASSETS_DIR, "community.csv"))
    for m in msgs[-20:][::-1]:
        st.write(f"> {m}")

# ----------------- Reminders -----------------
elif menu == "🔔 Reminders":
    st.header("🔔 Reminders")
    tm = st.time_input("Reminder time (local):")
    rm_text = st.text_input("Reminder message:")
    if st.button("Set Reminder"):
        ts = datetime.now().replace(hour=tm.hour, minute=tm.minute, second=0, microsecond=0)
        add_reminder(ts.isoformat(), rm_text, os.path.join(ASSETS_DIR, "reminders.json"))
        st.success("Reminder saved (shows when app is open).")
        st.session_state.refresh = not st.session_state.refresh
    # show due reminders (simple)
    due = due_reminders(os.path.join(ASSETS_DIR, "reminders.json"))
    if due:
        st.warning("Reminders due now / soon:")
        for d in due:
            st.write(f"- {d.get('time','')} : {d.get('message','')}")

# ----------------- Settings -----------------
elif menu == "⚙️ Settings":
    st.header("⚙️ Settings & Data")
    st.markdown("You can inspect stored files (mood data, journals, tasks, favorites).")
    st.write("Files in assets:")
    for f in os.listdir(ASSETS_DIR):
        st.write("-", f)
    if st.button("Open mood_data.csv"):
        path = os.path.join(ASSETS_DIR, "mood_data.csv")
        st.write(pd.read_csv(path))

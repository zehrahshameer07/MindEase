# journal_module.py
import os
from datetime import datetime
from mood_module import simple_sentiment

def ensure_journal_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

def save_journal_entry(text, mood, folder_path):
    ensure_journal_dir(folder_path)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    file = os.path.join(folder_path, f"entry_{ts}.txt")
    sentiment = simple_sentiment(text)
    with open(file, "w", encoding="utf-8") as f:
        f.write(f"timestamp:{datetime.now().isoformat()}\n")
        f.write(f"mood:{mood}\n")
        f.write(f"sentiment:{sentiment}\n\n")
        f.write(text)
    return file

def basic_sentiment(text: str) -> str:
    """
    A very simple sentiment analysis function.
    Classifies text as Positive, Negative, or Neutral.
    """
    positive_words = ["happy", "great", "love", "good", "awesome", "joy", "grateful"]
    negative_words = ["sad", "bad", "angry", "hate", "tired", "depressed", "anxious"]

    text_lower = text.lower()

    if any(word in text_lower for word in positive_words):
        return "Positive"
    elif any(word in text_lower for word in negative_words):
        return "Negative"
    else:
        return "Neutral"

def recursive_search_journals(folder, keyword):
    results = []
    if not os.path.exists(folder):
        return results
    def _search(path):
        for entry in os.listdir(path):
            p = os.path.join(path, entry)
            if os.path.isdir(p):
                _search(p)
            elif entry.lower().endswith(".txt"):
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        content = f.read()
                    if keyword.lower() in content.lower():
                        idx = content.lower().find(keyword.lower())
                        start = max(0, idx-40)
                        snippet = content[start:start+120].replace("\n"," ")
                        results.append({"file":p, "snippet":snippet})
                except:
                    continue
    _search(folder)
    return results

def list_journal_entries(folder):
    if not os.path.exists(folder):
        return []
    files = sorted(os.listdir(folder), reverse=True)
    return files

def generate_wordcloud_image(folder):
    # returns PIL image or None
    try:
        from wordcloud import WordCloud
        from PIL import Image
    except Exception:
        return None
    text_all = ""
    for root,_,files in os.walk(folder):
        for f in files:
            if f.lower().endswith(".txt"):
                try:
                    with open(os.path.join(root,f),"r",encoding="utf-8") as fh:
                        text_all += fh.read() + " "
                except:
                    continue
    if not text_all.strip():
        return None
    wc = WordCloud(width=800, height=400, background_color="white").generate(text_all)
    img = wc.to_image()
    return img

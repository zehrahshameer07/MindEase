# quote_module.py
import csv, random, os
from datetime import date

def load_quotes(path):
    quotes = []
    if not os.path.exists(path):
        return quotes
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                r['positivity'] = float(r.get('positivity', 0) or 0)
                quotes.append(r)
    except:
        pass
    return quotes

def get_random_quote(path, category=None):
    q = load_quotes(path)
    if category:
        pool = [x for x in q if x.get('category','').lower()==category.lower()]
        pool = pool or q
    else:
        pool = q
    return random.choice(pool) if pool else {}

def get_sorted_quotes_by_positivity(path, reverse=True):
    q = load_quotes(path)
    q.sort(key=lambda x: x.get('positivity',0.0), reverse=reverse)
    return q

def save_favorite_quote(quote_dict, fav_path):
    if not quote_dict:
        return
    if not os.path.exists(os.path.dirname(fav_path)):
        os.makedirs(os.path.dirname(fav_path))
    exists = os.path.exists(fav_path)
    with open(fav_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=['quote','author','positivity','category'])
        if not exists:
            writer.writeheader()
        writer.writerow({
            'quote': quote_dict.get('quote',''),
            'author': quote_dict.get('author',''),
            'positivity': quote_dict.get('positivity',''),
            'category': quote_dict.get('category','')
        })

def load_favorites(path):
    return load_quotes(path)

def generate_affirmation():
    phrases = [
        "You are capable of great things", "Small steps lead to big changes",
        "It's okay to have a bad day — be kind to yourself"
    ]
    emojis = ["✨","🌟","💪","🌿","😊"]
    return random.choice(phrases) + " " + random.choice(emojis)

def quote_of_the_day(path):
    q = load_quotes(path)
    if not q:
        return {}
    idx = date.today().toordinal() % len(q)
    return q[idx]

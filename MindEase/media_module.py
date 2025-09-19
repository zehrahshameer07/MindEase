# media_module.py
import csv, os
from PIL import Image

def load_music_links(path):
    rows=[]
    if not os.path.exists(path):
        return rows
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return rows

def get_music_by_category(path, category="calm"):
    rows = load_music_links(path)
    return [r for r in rows if r.get('category','').lower()==category.lower()]

def load_images(folder):
    imgs=[]
    if not os.path.exists(folder):
        return imgs
    for f in os.listdir(folder):
        if any(f.lower().endswith(ext) for ext in (".png",".jpg",".jpeg")):
            try:
                imgs.append(os.path.join(folder,f))
            except:
                continue
    return imgs

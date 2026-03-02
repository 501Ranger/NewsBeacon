import json
import os

import sys

# In a PyInstaller bundle, sys._MEIPASS exists, but we want to store user data NEXT to the .exe, not inside the temp folder.
if getattr(sys, 'frozen', False):
    # PyInstaller creates a temp folder and stores path in _MEIPASS, 
    # but sys.executable is the path to the actual .exe
    base_dir = os.path.dirname(sys.executable)
else:
    # Running from normal python script
    base_dir = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(base_dir, "settings.json")

DEFAULT_CONFIG = {
    "PORT": 5088,
    "XXTUI_TOKEN": "",
    "GEMINI_API_KEY": "",
    "RSS_FEEDS": [
        {"name": "BBC News", "url": "http://feeds.bbci.co.uk/news/world/rss.xml"},
        {"name": "Reuters World", "url": "https://feeds.reuters.com/Reuters/worldNews"},
        {"name": "NYT World", "url": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml"}
    ],
    "SCHEDULE_TIMES": ["08:00", "12:00", "20:00"]
}

def load_config():
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG
    
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return DEFAULT_CONFIG

def save_config(config):
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)

def get_db_path():
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "news.db")

import sqlite3
import datetime
from config import DB_PATH

def init_db():
    """Initialize the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sent_news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feed_name TEXT,
            title TEXT,
            link TEXT UNIQUE,
            published_at TEXT,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def is_news_sent(link: str, title: str) -> bool:
    """
    Check if a news item was already sent.
    We check by link directly.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check by exact link
    cursor.execute('SELECT 1 FROM sent_news WHERE link = ?', (link,))
    if cursor.fetchone():
        conn.close()
        return True
        
    # Check by exact title
    cursor.execute('SELECT 1 FROM sent_news WHERE title = ?', (title,))
    if cursor.fetchone():
        conn.close()
        return True
        
    conn.close()
    return False

def mark_news_sent(feed_name: str, title: str, link: str, published_at: str):
    """Record that a news item has been sent."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO sent_news (feed_name, title, link, published_at)
            VALUES (?, ?, ?, ?)
        ''', (feed_name, title, link, published_at))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    finally:
        conn.close()

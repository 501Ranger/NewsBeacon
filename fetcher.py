import feedparser
import socket
from typing import List, Dict

# Set default timeout for feedparser (urllib)
socket.setdefaulttimeout(15)

def fetch_feed(url: str, name: str) -> List[Dict]:
    """
    Fetch an RSS feed and parse out the items.
    Returns a list of dictionaries with title, link, and published date.
    """
    print(f"Fetching feed: {name} ({url})")
    try:
        parsed = feedparser.parse(url)
        items = []
        for entry in parsed.entries:
            title = entry.get('title', 'No Title')
            link = entry.get('link', '')
            published = entry.get('published', '')
            
            # Simple clean up
            if link:
                items.append({
                    "feed_name": name,
                    "title": title,
                    "link": link,
                    "published_at": published
                })
        return items
    except Exception as e:
        print(f"Error fetching {name} ({url}): {e}")
        return []

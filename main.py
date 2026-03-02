import time
import schedule
import threading
import config
import app # our flask app
import config_manager
from database import init_db, is_news_sent, mark_news_sent
from fetcher import fetch_feed
from notifier import push_news

def job():
    # Reload config every time job starts just in case GUI changed it
    config.reload()
    
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Starting news fetch job...")
    
    # Track new items to push
    new_items_to_push = []
    
    # Use dynamic feeds from config
    for feed_info in config.RSS_FEEDS:
        name = feed_info.get("name", "Unknown")
        url = feed_info.get("url", "")
        if not url: continue
        
        # Fetch news
        fetched_items = fetch_feed(url, name)
        
        for item in fetched_items:
            # Check duplication
            if not is_news_sent(item["link"], item["title"]):
                # Mark as sent
                mark_news_sent(name, item["title"], item["link"], item.get("published_at", ""))
                # Add to push list
                new_items_to_push.append(item)
                
    # Push to xxtui
    if new_items_to_push:
        print(f"Found {len(new_items_to_push)} new items. Sending push...")
        push_news(new_items_to_push)
    else:
        print("No new items found.")

def run_scheduler():
    # Setup schedule
    # Note: We clear existing jobs if we want to support dynamic schedule changes live.
    # For now, we'll just register them at boot.
    schedule.clear()
    for t in config.SCHEDULE_TIMES:
        print(f"Scheduled for {t} daily")
        schedule.every().day.at(t).do(job)
        
    print("Scheduler thread started.")
    
    while True:
        # Check if config times changed (simple check)
        # Ideally, we'd only reload if changed.
        schedule.run_pending()
        time.sleep(10)

def main():
    print("Initialize system...")
    init_db()
    
    # Share the job function with the web app so it can trigger it
    app.trigger_job_func = job

    # 1. Start Scheduler in background
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    
    # 2. Start Web GUI in foreground (blocks main)
    # This keeps the main process alive.
    app.run_gui(port=config.PORT)

if __name__ == "__main__":
    main()

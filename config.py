import os
from config_manager import load_config as _load_config, get_db_path as _get_db_path

def reload():
    config_dict = _load_config()
    globals().update({
        "PORT": config_dict.get("PORT", 5088),
        "XXTUI_TOKEN": config_dict.get("XXTUI_TOKEN", ""),
        "GEMINI_API_KEY": config_dict.get("GEMINI_API_KEY", ""),
        "RSS_FEEDS": config_dict.get("RSS_FEEDS", []),
        "SCHEDULE_TIMES": config_dict.get("SCHEDULE_TIMES", ["08:00", "12:00", "20:00"]),
        "DB_PATH": _get_db_path()
    })

# Initial load
reload()

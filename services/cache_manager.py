import json
import os
from datetime import datetime, timedelta
from storage.storage_manager import DATA_DIR

CACHE_FILE = os.path.join(DATA_DIR, "weather_cache.json")


def save_cache(report):
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    data = {"saved_at": datetime.now().isoformat(), "report": report}
    temporary_file = CACHE_FILE + ".tmp"
    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False)
    os.replace(temporary_file, CACHE_FILE)


def load_cache(max_minutes=60, city=None):
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        saved = datetime.fromisoformat(data["saved_at"])
        report = data["report"]
        if datetime.now() - saved > timedelta(minutes=max_minutes):
            return None, None
        if city and report.get("location", {}).get("name", "").lower() != city.lower():
            return None, None
        return report, saved
    except (OSError, ValueError, KeyError, TypeError):
        return None, None

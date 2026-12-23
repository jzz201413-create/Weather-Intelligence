import csv
import json
import os
from datetime import datetime

APP_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "WeatherIntelligence")
DATA_DIR = os.path.join(APP_DIR, "data")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
HISTORY_FILE = os.path.join(DATA_DIR, "weather_history.csv")


def make_data_folder():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def load_settings():
    make_data_folder()
    settings = {"default_city": "Cyberjaya", "favorites": ["Cyberjaya", "Hangzhou", "Kuala Lumpur"]}
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)
        if isinstance(saved, dict):
            settings.update(saved)
        if not isinstance(settings.get("favorites"), list):
            settings["favorites"] = []
    except (OSError, ValueError, TypeError):
        pass
    return settings


def save_settings(settings):
    make_data_folder()
    temporary_file = SETTINGS_FILE + ".tmp"
    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(settings, file, ensure_ascii=False, indent=2)
    os.replace(temporary_file, SETTINGS_FILE)


def append_history(report):
    make_data_folder()
    exists = os.path.exists(HISTORY_FILE)
    current = report["current"]
    location = report["location"]
    fields = ["queried_at", "city", "country", "temperature", "feels_like", "humidity", "condition"]
    with open(HISTORY_FILE, "a", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        if not exists:
            writer.writeheader()
        writer.writerow({
            "queried_at": datetime.now().isoformat(timespec="minutes"),
            "city": location.get("name"),
            "country": location.get("country"),
            "temperature": current.get("temperature"),
            "feels_like": current.get("feels_like"),
            "humidity": current.get("humidity"),
            "condition": current.get("condition")
        })


def load_history(limit=100):
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", newline="", encoding="utf-8-sig") as file:
            rows = list(csv.DictReader(file))
        rows.reverse()
        return rows[:limit]
    except (OSError, csv.Error):
        return []

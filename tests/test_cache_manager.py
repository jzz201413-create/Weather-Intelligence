import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from services.cache_manager import load_cache, save_cache


class CacheFallbackTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.cache_file = Path(self.temp_dir.name) / "weather_cache.json"
        self.patch_cache_path = patch("services.cache_manager.CACHE_FILE", str(self.cache_file))
        self.patch_cache_path.start()
        self.report = {
            "location": {"name": "Petaling", "country": "Malaysia"},
            "current": {"temperature": 26},
        }

    def tearDown(self):
        self.patch_cache_path.stop()
        self.temp_dir.cleanup()

    def test_returns_recent_cache_for_the_requested_city(self):
        save_cache(self.report)

        cached, saved_at = load_cache(max_minutes=60, city="Petaling")

        self.assertEqual(cached, self.report)
        self.assertIsInstance(saved_at, datetime)

    def test_does_not_return_cache_for_another_city(self):
        save_cache(self.report)

        self.assertEqual(load_cache(max_minutes=60, city="Hangzhou"), (None, None))

    def test_ignores_stale_cache(self):
        save_cache(self.report)
        with self.cache_file.open("r", encoding="utf-8") as file:
            stored = json.load(file)
        stored["saved_at"] = (datetime.now() - timedelta(hours=2)).isoformat()
        with self.cache_file.open("w", encoding="utf-8") as file:
            json.dump(stored, file)

        self.assertEqual(load_cache(max_minutes=60, city="Petaling"), (None, None))

    def test_ignores_corrupt_cache_file(self):
        self.cache_file.write_text("{broken", encoding="utf-8")

        self.assertEqual(load_cache(max_minutes=60, city="Petaling"), (None, None))


if __name__ == "__main__":
    unittest.main()

import unittest
from analysis.forecast_processor import build_report


class ForecastProcessorTests(unittest.TestCase):
    def setUp(self):
        self.location = {"name": "Test City", "country": "Test", "timezone": "UTC"}
        self.raw = {
            "timezone": "UTC",
            "current": {"time": "2026-12-22T10:00", "temperature_2m": 28, "apparent_temperature": 31, "relative_humidity_2m": 70, "wind_speed_10m": 8, "wind_gusts_10m": 12, "precipitation": 0, "weather_code": 1},
            "hourly": {"time": ["2026-12-22T00:00", "2026-12-22T01:00", "2026-12-22T10:00", "2026-12-22T11:00"], "temperature_2m": [22, 22, 28, 29], "precipitation_probability": [0, 0, 35, 45], "precipitation": [0, 0, 0, 0], "weather_code": [0, 0, 1, 2], "wind_speed_10m": [2, 2, 8, 9]},
            "daily": {"time": ["2026-12-22"], "temperature_2m_max": [30], "temperature_2m_min": [22], "precipitation_probability_max": [45], "precipitation_sum": [0.2], "wind_speed_10m_max": [15], "weather_code": [2], "sunrise": ["06:00"], "sunset": ["18:00"]}
        }

    def test_hourly_forecast_starts_at_current_hour(self):
        report = build_report(self.location, self.raw)
        self.assertEqual(report["hourly"][0]["time"], "2026-12-22T10:00")
        self.assertEqual(report["current"]["rain_probability"], 35)

    def test_hourly_forecast_is_limited_to_available_next_hours(self):
        report = build_report(self.location, self.raw)
        self.assertEqual(len(report["hourly"]), 2)

    def test_daily_data_is_preserved(self):
        report = build_report(self.location, self.raw)
        self.assertEqual(report["daily"][0]["max"], 30)

    def test_missing_current_temperature_is_rejected(self):
        raw = dict(self.raw)
        raw["current"] = dict(self.raw["current"])
        raw["current"]["temperature_2m"] = None
        with self.assertRaises(ValueError):
            build_report(self.location, raw)


if __name__ == "__main__":
    unittest.main()

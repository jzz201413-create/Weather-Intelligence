import unittest
from unittest.mock import Mock, patch

from services.location_service import LocationError, geocode_city
from services.weather_api import WeatherAPIError, fetch_weather


class ServiceResponseTests(unittest.TestCase):
    @patch("services.location_service.requests.get")
    def test_rejects_non_object_geocoding_response(self, get):
        response = Mock()
        response.json.return_value = []
        get.return_value = response

        with self.assertRaisesRegex(LocationError, "格式无效"):
            geocode_city("Petaling")

    @patch("services.location_service.requests.get")
    def test_ignores_non_object_geocoding_results(self, get):
        response = Mock()
        response.json.return_value = {"results": [None, "invalid"]}
        get.return_value = response

        with self.assertRaisesRegex(LocationError, "没有找到"):
            geocode_city("Petaling")

    @patch("services.weather_api.requests.get")
    def test_rejects_incomplete_weather_response(self, get):
        response = Mock()
        response.json.return_value = {
            "current": {"temperature_2m": 25},
            "hourly": {"time": "not-a-list"},
            "daily": {"time": []},
        }
        get.return_value = response

        with self.assertRaisesRegex(WeatherAPIError, "不完整"):
            fetch_weather({"latitude": 3.1, "longitude": 101.6})


if __name__ == "__main__":
    unittest.main()

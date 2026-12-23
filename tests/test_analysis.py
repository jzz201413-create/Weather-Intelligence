import unittest
from analysis.rainfall_analyzer import analyze_rainfall, umbrella_advice
from analysis.temperature_analyzer import analyze_temperature
from analysis.outfit_advisor import generate_advice
from analysis.weather_condition import describe_code

class AnalysisTests(unittest.TestCase):
    def test_rainfall_boundaries(self):
        self.assertEqual(analyze_rainfall(80), "极高")
        self.assertEqual(analyze_rainfall(0), "极低")
        self.assertEqual(umbrella_advice(65), "建议携带雨伞")
    def test_temperature(self):
        self.assertIn("炎热", analyze_temperature(30, 34))
    def test_advisor(self):
        advice = generate_advice({"temperature": 30, "feels_like": 34, "rain_probability": 70, "wind_speed": 8}, "高")
        self.assertTrue(advice["umbrella"])
        self.assertIn("轻薄", advice["clothing"])
    def test_weather_code(self):
        self.assertEqual(describe_code(95), "雷暴")

if __name__ == "__main__": unittest.main()

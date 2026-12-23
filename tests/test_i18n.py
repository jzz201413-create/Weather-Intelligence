import unittest

from ui.i18n import translate


class TranslationTests(unittest.TestCase):
    def test_translates_navigation_and_actions(self):
        self.assertEqual(translate("收藏地点", "en"), "Saved places")
        self.assertEqual(translate("查询天气  →", "en"), "Get weather  →")

    def test_translates_weather_recommendations_and_conditions(self):
        self.assertEqual(translate("晴朗", "en"), "Clear")
        self.assertEqual(translate("建议携带雨伞", "en"), "Bring an umbrella")
        self.assertEqual(translate("今日降雨概率很高，出行前留意天气变化。", "en"), "Rain is very likely today. Check conditions before heading out.")
        self.assertIn("base layer", translate("保暖分层穿搭：贴身保暖层、厚外套与长裤。", "en"))

    def test_user_data_is_left_untouched_and_english_can_return_to_chinese(self):
        self.assertEqual(translate("Petaling", "en"), "Petaling")
        self.assertEqual(translate("Saved places", "zh"), "收藏地点")


if __name__ == "__main__":
    unittest.main()

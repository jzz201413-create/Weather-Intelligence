import unittest

from utils.validators import validate_city


class CityValidationTests(unittest.TestCase):
    def test_rejects_empty_city(self):
        self.assertEqual(validate_city("   "), (False, "请输入城市名称。"))

    def test_rejects_numeric_only_city(self):
        valid, message = validate_city("666")
        self.assertFalse(valid)
        self.assertIn("数字", message)

    def test_rejects_city_name_over_limit(self):
        valid, message = validate_city("a" * 81)
        self.assertFalse(valid)
        self.assertIn("80", message)

    def test_strips_spaces_from_valid_city(self):
        self.assertEqual(validate_city("  Kuala Lumpur  "), (True, "Kuala Lumpur"))


if __name__ == "__main__":
    unittest.main()

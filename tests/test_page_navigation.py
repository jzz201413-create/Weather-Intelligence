import unittest
from unittest.mock import Mock

from ui.main_window import WeatherApp


class PageNavigationTests(unittest.TestCase):
    def test_refresh_keeps_the_current_page(self):
        app = WeatherApp.__new__(WeatherApp)
        app.active_page = "insights"
        app.show_page = Mock()

        app.refresh_visible_page()

        app.show_page.assert_called_once_with("insights")

    def test_refresh_defaults_to_overview_before_first_page_is_selected(self):
        app = WeatherApp.__new__(WeatherApp)
        app.active_page = None
        app.show_page = Mock()

        app.refresh_visible_page()

        app.show_page.assert_called_once_with("overview")


if __name__ == "__main__":
    unittest.main()
